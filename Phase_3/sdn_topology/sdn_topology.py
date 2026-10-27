
#!/usr/bin/env python3

import time

from mininet.cli import CLI
from mininet.link import TCLink
from mininet.log import info, setLogLevel
from mininet.net import Mininet
from mininet.node import OVSSwitch, RemoteController


def run_topology():

  net = Mininet(
     controller=None,
     switch=OVSSwitch,
     link=TCLink,
     build=False,
     autoSetMacs=True
  )

  net.addController( 'c0', controller=RemoteController, ip='127.0.0.1', port=6653 )
  
  #Hosts

  net.addHost('h1', ip='10.0.1.10/24')
  net.addHost('h2', ip='10.0.1.20/24')

  #Switches

  net.addSwitch('s1', protocols='OpenFlow13')
  net.addSwitch('s2', protocols='OpenFlow13')
  net.addSwitch('s3', protocols='OpenFlow13')
  net.addSwitch('s4', protocols='OpenFlow13')


  #Preserve the Phase 2 topology and link order

  net.addLink('h1', 's1')
  net.addLink('s1', 's2', bw=10)
  net.addLink('s2', 's4', bw=10)
  net.addLink('s1', 's3', bw=10)
  net.addLink('s3', 's4', bw=10)
  net.addLink('s1', 's4', bw=10)
  net.addLink('s4', 'h2')

  net.build()
  net.start()


  info('\n*** Waiting for network initialization\n')
  time.sleep(3)

  info('\n*** Phase 3 topology is running\n')
  info('*** Ryu controller: 127.0.0.1:6653\n')

  CLI(net)
  net.stop()


if __name__ == '__main__':
   setLogLevel('info')
   run_topology()
