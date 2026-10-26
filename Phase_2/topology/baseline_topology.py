
#!/usr/bin/env python3


from mininet.net import Mininet
from mininet.node import OVSBridge
from mininet.link import TCLink
from mininet.cli import CLI
from mininet.log import setLogLevel, info
from time import sleep

def create_topology():
  """
   Phase 2 - Baseline Multi-Path Network Topolgy
   H1 -> S1
   H2 -> S4

   Inter-switch links:
   S1-S2
   S2-S4
   S1-S3
   S3-S4
   S1-S4

  All Inter-switch links:
  10 Mbps

  Host addressing:
  H1 = 10.0.1.10/24
  H2 = 10.0.1.20/24

  Phase 2 intentionally uses:
  - Mininet
  - Open vSwitch
  - No Ryu controller
  - No energy-aware routing
  - No optimization

  """

  net = Mininet(controller=None, switch=OVSBridge, link=TCLink, autoSetMacs=True)

  info("\n*** Adding switches\n")

  s1 = net.addSwitch("s1")
  s2 = net.addSwitch("s2")
  s3 = net.addSwitch("s3")
  s4 = net.addSwitch("s4")

  h1 = net.addHost(
       "h1",
       ip="10.0.1.10/24"
  )

  h2 = net.addHost(
       "h2",
       ip="10.0.1.20/24"
  )


  info("*** Creating links\n")

  # Host - switch Links
  net.addLink(h1, s1)
  net.addLink(h2, s4)


  #Inter-switch LInks
  #ALL configured to 10 Mbps
  net.addLink(s1, s2, cls=TCLink, bw=10)
  net.addLink(s2, s4, cls=TCLink, bw=10)
  net.addLink(s1, s3, cls=TCLink, bw=10)
  net.addLink(s3, s4, cls=TCLink, bw=10)
  net.addLink(s1, s4, cls=TCLink, bw=10)

  info("*** Starting network\n")

  net.start()

  info("\n*** Enabling STP on all switches\n")

  for sw in (s1, s2, s3, s4):
   sw.cmd("ovs-vsctl set Bridge %s stp_enable=true" % sw.name)

  info("*** Waiting 30 seconds for STP convergence\n")
  sleep(30)

  info("*** Verifying STP configuration\n")

  for sw in (s1, s2, s3, s4):
   result = sw.cmd("ovs-vsctl get Bridge %s stp_enable" % sw.name)
   info("%s STP: %s" % (sw.name, result.strip()))

  info("*** Network started; entering Mininet CLI\n")

  info("\n*** Host IP configuration\n")

  h1.cmd("ip addr show")
  h2.cmd("ip addr show")

  info("\n*** Network topology\n")

  net["h1"].cmd("ip addr show")
  net["h2"].cmd("ip addr show")

  info("\n*** Entering Mininet CLI\n")
  info("*** Type 'exit' to step the network.\n\n")

  CLI(net)

  info("\n*** Stopping network\n")
  net.stop()


if __name__ == "__main__":
   setLogLevel("info")
   create_topology()


