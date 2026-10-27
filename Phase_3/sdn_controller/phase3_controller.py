


from ryu.base import app_manager
from ryu.controller import ofp_event
from ryu.controller.handler import CONFIG_DISPATCHER, set_ev_cls
from ryu.ofproto import ofproto_v1_3


class Phase3Controller(app_manager.RyuApp):

    OFP_VERSIONS = [ofproto_v1_3.OFP_VERSION]

    # Change to P2 or P3 when testing alternate paths.
    SELECTED_PATH = "P3"

    HOST1_IP = "10.0.1.10"
    HOST2_IP = "10.0.1.20"

    # Each entry: (switch DPID, ingress port, egress port)
    PATHS = {
    "P1": [
        (1, 1, 4),  # S1: H1 -> direct S4 link
        (4, 3, 4),  # S4: direct S1 link -> H2
    ],
    "P2": [
        (1, 1, 2),  # S1: H1 -> S2
        (2, 1, 2),  # S2: S1 -> S4
        (4, 1, 4),  # S4: S2 -> H2
    ],
    "P3": [
        (1, 1, 3),  # S1: H1 -> S3
        (3, 1, 2),  # S3: S1 -> S4
        (4, 2, 4),  # S4: S3 -> H2
    ], }

    def __init__(self, *args, **kwargs):
        super(Phase3Controller, self).__init__(*args, **kwargs)

        if self.SELECTED_PATH not in self.PATHS:
            raise ValueError("SELECTED_PATH must be P1, P2, or P3")

        self.logger.info(
            "Phase 3 controller started. Selected path: %s",
            self.SELECTED_PATH
        )

    def add_flow(self, datapath, match, out_port):
        parser = datapath.ofproto_parser
        ofproto = datapath.ofproto

        actions = [parser.OFPActionOutput(out_port)]
        instructions = [
            parser.OFPInstructionActions(
                ofproto.OFPIT_APPLY_ACTIONS,
                actions
            )
        ]

        flow = parser.OFPFlowMod(
            datapath=datapath,
            priority=100,
            match=match,
            instructions=instructions
        )
        datapath.send_msg(flow)

    @set_ev_cls(ofp_event.EventOFPSwitchFeatures, CONFIG_DISPATCHER)
    def switch_features_handler(self, ev):
        datapath = ev.msg.datapath
        dpid = datapath.id
        parser = datapath.ofproto_parser

        path = self.PATHS[self.SELECTED_PATH]

        # Forward traffic from H1 to H2 along the selected path.
        for switch_id, in_port, out_port in path:
            if dpid == switch_id:
                self.add_flow(
                    datapath,
                    parser.OFPMatch(
                        in_port=in_port,
                        eth_type=0x0806
                    ),
                    out_port
                )

                self.add_flow(
                    datapath,
                    parser.OFPMatch(
                        in_port=in_port,
                        eth_type=0x0800,
                        ipv4_src=self.HOST1_IP,
                        ipv4_dst=self.HOST2_IP
                    ),
                    out_port
                )

        # Install the reverse-direction rules.
        for switch_id, in_port, out_port in reversed(path):
            if dpid == switch_id:
                reverse_in = out_port
                reverse_out = in_port

                self.add_flow(
                    datapath,
                    parser.OFPMatch(
                        in_port=reverse_in,
                        eth_type=0x0806
                    ),
                    reverse_out
                )

                self.add_flow(
                    datapath,
                    parser.OFPMatch(
                        in_port=reverse_in,
                        eth_type=0x0800,
                        ipv4_src=self.HOST2_IP,
                        ipv4_dst=self.HOST1_IP
                    ),
                    reverse_out
                )

        self.logger.info(
            "Switch %s connected; configured path %s",
            dpid,
            self.SELECTED_PATH
        )

