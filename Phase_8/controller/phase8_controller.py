import json

from ryu.base import app_manager
from ryu.controller import ofp_event
from ryu.controller.handler import (
    CONFIG_DISPATCHER,
    DEAD_DISPATCHER,
    MAIN_DISPATCHER,
    set_ev_cls
)
from ryu.ofproto import ofproto_v1_3
from ryu.app.wsgi import WSGIApplication, ControllerBase, route
from ryu.lib import hub
from webob import Response


class Phase8Controller(app_manager.RyuApp):

    OFP_VERSIONS = [ofproto_v1_3.OFP_VERSION]
    _CONTEXTS = {"wsgi": WSGIApplication}

    HOST1_IP = "10.0.1.10"
    HOST2_IP = "10.0.1.20"

    PATHS = {
        "P1": [(1, 1, 4), (4, 4, 1)],
        "P2": [(1, 1, 2), (2, 1, 2), (4, 2, 1)],
        "P3": [(1, 1, 3), (3, 1, 2), (4, 3, 1)]
    }

    EXPECTED_SWITCHES = {1, 2, 3, 4}
    PHASE8_COOKIE = 0x504841534538
    BARRIER_TIMEOUT = 5

    def __init__(self, *args, **kwargs):
        super(Phase8Controller, self).__init__(*args, **kwargs)

        self.datapaths = {}
        self.selected_path = "P3"

        self.update_lock = hub.Semaphore(1)

        self.pending_barriers = {}
        self.pending_flowmods = {}

        self.last_update_status = "initialized"
        self.last_update_error = None

        wsgi = kwargs["wsgi"]
        wsgi.register(
            Phase8PathAPI,
            {"phase8_app": self}
        )

        self.logger.info(
            "Phase 8 controller initialized. Initial path: P3"
        )

    def get_rule_specs(self, path_name):
        path = self.PATHS[path_name]
        specs = []

        for dpid, in_port, out_port in reversed(path):
            specs.append((
                dpid,
                {
                    "in_port": in_port,
                    "eth_type": 0x0806
                },
                out_port
            ))

            specs.append((
                dpid,
                {
                    "in_port": in_port,
                    "eth_type": 0x0800,
                    "ipv4_src": self.HOST1_IP,
                    "ipv4_dst": self.HOST2_IP
                },
                out_port
            ))

            specs.append((
                dpid,
                {
                    "in_port": out_port,
                    "eth_type": 0x0806
                },
                in_port
            ))

            specs.append((
                dpid,
                {
                    "in_port": out_port,
                    "eth_type": 0x0800,
                    "ipv4_src": self.HOST2_IP,
                    "ipv4_dst": self.HOST1_IP
                },
                in_port
            ))

        return specs

    def _new_transaction(self):
        return {
            "event": hub.Event(),
            "pending": set(),
            "barrier_keys": set(),
            "flow_keys": set(),
            "errors": []
        }

    def _track_flowmod(self, datapath, message, transaction):
        datapath.set_xid(message)

        key = (datapath.id, message.xid)

        self.pending_flowmods[key] = transaction
        transaction["flow_keys"].add(key)

        datapath.send_msg(message)

    def _send_barriers(self, transaction, datapath_ids):
        for dpid in sorted(set(datapath_ids)):
            datapath = self.datapaths.get(dpid)

            if datapath is None:
                raise RuntimeError(
                    "Switch {} disconnected before barrier.".format(dpid)
                )

            parser = datapath.ofproto_parser
            barrier = parser.OFPBarrierRequest(datapath)

            datapath.set_xid(barrier)

            key = (dpid, barrier.xid)

            transaction["pending"].add(key)
            transaction["barrier_keys"].add(key)
            self.pending_barriers[key] = transaction

            datapath.send_msg(barrier)

    def _cleanup_transaction(self, transaction):
        for key in transaction["barrier_keys"]:
            if self.pending_barriers.get(key) is transaction:
                self.pending_barriers.pop(key, None)

        for key in transaction["flow_keys"]:
            if self.pending_flowmods.get(key) is transaction:
                self.pending_flowmods.pop(key, None)

    def _wait_for_transaction(self, transaction):
        transaction["event"].wait(self.BARRIER_TIMEOUT)

        pending = sorted(transaction["pending"])
        errors = list(transaction["errors"])

        self._cleanup_transaction(transaction)

        if pending:
            raise RuntimeError(
                "Barrier timeout. Switches without confirmation: {}".format(
                    [dpid for dpid, xid in pending]
                )
            )

        if errors:
            raise RuntimeError(
                "OpenFlow switch error: {}".format("; ".join(errors))
            )

    def send_rule(
        self, datapath, match_fields, out_port, transaction=None
    ):
        parser = datapath.ofproto_parser
        ofproto = datapath.ofproto

        match = parser.OFPMatch(**match_fields)
        actions = [parser.OFPActionOutput(out_port)]

        instructions = [
            parser.OFPInstructionActions(
                ofproto.OFPIT_APPLY_ACTIONS,
                actions
            )
        ]

        message = parser.OFPFlowMod(
            datapath=datapath,
            cookie=self.PHASE8_COOKIE,
            priority=200,
            match=match,
            instructions=instructions
        )

        if transaction is None:
            datapath.send_msg(message)
        else:
            self._track_flowmod(datapath, message, transaction)

    def delete_rule(
        self, datapath, match_fields, transaction=None
    ):
        parser = datapath.ofproto_parser
        ofproto = datapath.ofproto

        message = parser.OFPFlowMod(
            datapath=datapath,
            command=ofproto.OFPFC_DELETE,
            table_id=0,
            cookie=self.PHASE8_COOKIE,
            cookie_mask=0xffffffffffffffff,
            priority=200,
            out_port=ofproto.OFPP_ANY,
            out_group=ofproto.OFPG_ANY,
            match=parser.OFPMatch(**match_fields)
        )

        if transaction is None:
            datapath.send_msg(message)
        else:
            self._track_flowmod(datapath, message, transaction)

    def _run_barrier_stage(self, transaction, datapath_ids):
        try:
            self._send_barriers(transaction, datapath_ids)
            self._wait_for_transaction(transaction)
        except Exception:
            self._cleanup_transaction(transaction)
            raise

    def update_path(self, new_path):
        if new_path not in self.PATHS:
            raise ValueError("Path must be P1, P2 or P3.")

        self.update_lock.acquire()

        try:
            missing = self.EXPECTED_SWITCHES - set(self.datapaths)

            if missing:
                raise RuntimeError(
                    "Waiting for switches: " +
                    ", ".join(map(str, sorted(missing)))
                )

            previous_path = self.selected_path

            if new_path == previous_path:
                self.last_update_status = "already_selected"
                self.last_update_error = None

                return {
                    "previous_path": previous_path,
                    "selected_path": new_path,
                    "status": "already_selected",
                    "cleanup_status": "not_required"
                }

            old_specs = self.get_rule_specs(previous_path)
            new_specs = self.get_rule_specs(new_path)

            affected_switches = {
                dpid for dpid, _, _ in new_specs
            }

            # STAGE 1: Install new rules.
            install_transaction = self._new_transaction()

            try:
                for dpid, match_fields, out_port in new_specs:
                    self.send_rule(
                        self.datapaths[dpid],
                        match_fields,
                        out_port,
                        install_transaction
                    )

                self._run_barrier_stage(
                    install_transaction,
                    affected_switches
                )

            except Exception as error:
                self.last_update_status = "installation_unconfirmed"
                self.last_update_error = str(error)

                raise RuntimeError(
                    "New path installation was not fully confirmed. "
                    "Partial switch updates may have occurred. "
                    "Inspect OVS flow tables. Details: {}".format(error)
                )

            # New path rules have passed the installation barrier stage.
            self.selected_path = new_path

            # STAGE 2: Delete obsolete old-path rules.
            new_keys = {
                (dpid, tuple(sorted(match_fields.items())))
                for dpid, match_fields, _ in new_specs
            }

            obsolete_specs = [
                (dpid, match_fields)
                for dpid, match_fields, _ in old_specs
                if (
                    dpid,
                    tuple(sorted(match_fields.items()))
                ) not in new_keys
            ]

            if not obsolete_specs:
                self.last_update_status = "verified"
                self.last_update_error = None

                return {
                    "previous_path": previous_path,
                    "selected_path": new_path,
                    "status": "verified",
                    "cleanup_status": "complete"
                }

            delete_transaction = self._new_transaction()

            try:
                for dpid, match_fields in obsolete_specs:
                    self.delete_rule(
                        self.datapaths[dpid],
                        match_fields,
                        delete_transaction
                    )

                self._run_barrier_stage(
                    delete_transaction,
                    {
                        dpid for dpid, _ in obsolete_specs
                    }
                )

            except Exception as error:
                self.last_update_status = "cleanup_unconfirmed"
                self.last_update_error = str(error)

                self.logger.error(
                    "New path %s installed, but old-rule cleanup "
                    "was not fully confirmed: %s",
                    new_path,
                    error
                )

                return {
                    "previous_path": previous_path,
                    "selected_path": new_path,
                    "status": "degraded",
                    "cleanup_status": "unconfirmed",
                    "error": str(error)
                }

            self.last_update_status = "verified"
            self.last_update_error = None

            self.logger.info(
                "Path transition verified: %s -> %s",
                previous_path,
                new_path
            )

            return {
                "previous_path": previous_path,
                "selected_path": new_path,
                "status": "verified",
                "cleanup_status": "complete"
            }

        finally:
            self.update_lock.release()

    @set_ev_cls(ofp_event.EventOFPSwitchFeatures, CONFIG_DISPATCHER)
    def switch_features_handler(self, ev):
        datapath = ev.msg.datapath
        self.datapaths[datapath.id] = datapath

        for dpid, match_fields, out_port in self.get_rule_specs(
            self.selected_path
        ):
            if dpid == datapath.id:
                self.send_rule(datapath, match_fields, out_port)

        self.logger.info(
            "Switch %s connected. Current path: %s",
            datapath.id,
            self.selected_path
        )

    @set_ev_cls(
        ofp_event.EventOFPBarrierReply,
        MAIN_DISPATCHER
    )
    def barrier_reply_handler(self, ev):
        msg = ev.msg
        key = (msg.datapath.id, msg.xid)

        transaction = self.pending_barriers.pop(key, None)

        if transaction is None:
            return

        transaction["pending"].discard(key)

        if not transaction["pending"]:
            transaction["event"].set()

        self.logger.debug(
            "Barrier Reply received from switch %s, xid=%s",
            msg.datapath.id,
            msg.xid
        )

    @set_ev_cls(
        ofp_event.EventOFPErrorMsg,
        MAIN_DISPATCHER
    )
    def error_handler(self, ev):
        msg = ev.msg
        key = (msg.datapath.id, msg.xid)

        transaction = self.pending_flowmods.get(key)

        if transaction is None:
            transaction = self.pending_barriers.get(key)

        description = (
            "switch={}, xid={}, type={}, code={}".format(
                msg.datapath.id,
                msg.xid,
                msg.type,
                msg.code
            )
        )

        if transaction is not None:
            transaction["errors"].append(description)

            # A rejected barrier cannot produce a successful reply.
            if key in transaction["pending"]:
                transaction["pending"].discard(key)

                if not transaction["pending"]:
                    transaction["event"].set()

        self.logger.error(
            "OpenFlow error: %s",
            description
        )

    @set_ev_cls(
        ofp_event.EventOFPStateChange,
        [MAIN_DISPATCHER, DEAD_DISPATCHER]
    )
    def state_change_handler(self, ev):
        datapath = ev.datapath

        if ev.state == MAIN_DISPATCHER:
            self.datapaths[datapath.id] = datapath

        elif ev.state == DEAD_DISPATCHER:
            self.datapaths.pop(datapath.id, None)


class Phase8PathAPI(ControllerBase):

    def __init__(self, req, link, data, **config):
        super(Phase8PathAPI, self).__init__(
            req, link, data, **config
        )
        self.phase8_app = data["phase8_app"]

    @route(
        "phase8_path",
        "/phase8/path",
        methods=["POST"]
    )
    def select_path(self, req, **kwargs):
        try:
            body = json.loads(req.body.decode("utf-8"))
            path = body.get("path")

            if not isinstance(path, str):
                raise ValueError("JSON field 'path' must be a string.")

            result = self.phase8_app.update_path(path)

            status_code = (
                200 if result["status"] in
                ("verified", "already_selected")
                else 503
            )

            return Response(
                content_type="application/json",
                body=json.dumps(result).encode("utf-8"),
                status=status_code
            )

        except (ValueError, json.JSONDecodeError) as error:
            return Response(
                content_type="application/json",
                body=json.dumps({"error": str(error)}).encode("utf-8"),
                status=400
            )

        except RuntimeError as error:
            return Response(
                content_type="application/json",
                body=json.dumps({
                    "status": "failed",
                    "error": str(error)
                }).encode("utf-8"),
                status=503
            )

    @route(
        "phase8_status",
        "/phase8/status",
        methods=["GET"]
    )
    def get_status(self, req, **kwargs):
        result = {
            "selected_path": self.phase8_app.selected_path,
            "connected_switches": sorted(
                self.phase8_app.datapaths
            ),
            "last_update_status": (
                self.phase8_app.last_update_status
            ),
            "last_update_error": (
                self.phase8_app.last_update_error
            )
        }

        return Response(
            content_type="application/json",
            body=json.dumps(result).encode("utf-8"),
            status=200
        )
