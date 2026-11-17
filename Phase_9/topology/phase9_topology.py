

#!/usr/bin/env python3

from mininet.net import Mininet
from mininet.node import OVSSwitch, RemoteController
from mininet.link import TCLink
from mininet.cli import CLI
from mininet.log import setLogLevel, info


def create_topology():

    net = Mininet(
        controller=None,
        switch=OVSSwitch,
        link=TCLink,
        autoSetMacs=True,
        build=False
    )

    # Connect to the existing Phase 8 Ryu controller
    net.addController(
        "c0",
        controller=RemoteController,
        ip="127.0.0.1",
        port=6654
    )

    info("\n*** Adding OpenFlow 1.3 switches\n")

    s1 = net.addSwitch(
        "s1", dpid="0000000000000001",
        protocols="OpenFlow13", failMode="secure"
    )

    s2 = net.addSwitch(
        "s2", dpid="0000000000000002",
        protocols="OpenFlow13", failMode="secure"
    )

    s3 = net.addSwitch(
        "s3", dpid="0000000000000003",
        protocols="OpenFlow13", failMode="secure"
    )

    s4 = net.addSwitch(
        "s4", dpid="0000000000000004",
        protocols="OpenFlow13", failMode="secure"
    )

    info("*** Adding hosts\n")

    h1 = net.addHost("h1", ip="10.0.1.10/24")
    h2 = net.addHost("h2", ip="10.0.1.20/24")

    info("*** Creating links in Phase 2 port order\n")

    # Host-switch links
    net.addLink(h1, s1)
    net.addLink(h2, s4)

    # Inter-switch links: 10 Mbps
    net.addLink(s1, s2, cls=TCLink, bw=10)
    net.addLink(s2, s4, cls=TCLink, bw=10)
    net.addLink(s1, s3, cls=TCLink, bw=10)
    net.addLink(s3, s4, cls=TCLink, bw=10)
    net.addLink(s1, s4, cls=TCLink, bw=10)

    info("*** Building and starting network\n")

    net.build()
    net.start()

    info("\n*** Network started with Ryu controller\n")
    info("*** Waiting for OpenFlow switch registration\n")

    try:
        CLI(net)
    finally:
        info("*** Stopping network\n")
        net.stop()


if __name__ == "__main__":
    setLogLevel("info")
    create_topology()


