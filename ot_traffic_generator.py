#!/usr/bin/env python3
"""
Realistic OT Network Traffic Generator with Vendor MAC Addresses
Generates authentic industrial network traffic using raw Ethernet frames
Requires root privileges for raw socket access
"""

import random
import time
import threading
import socket
import struct
from datetime import datetime
import argparse
import os

class OTDevice:
    def __init__(self, device_id, ip_address, mac_address, device_type, vendor, protocols):
        self.device_id = device_id
        self.ip = ip_address
        self.mac = mac_address
        self.type = device_type
        self.vendor = vendor
        self.protocols = protocols
        self.last_activity = time.time()

class OTNetworkSimulator:
    def __init__(self, interface="eth0"):
        self.interface = interface
        self.running = True
        self.devices = self.create_realistic_ot_devices()
        
        # Check if running as root
        if os.geteuid() != 0:
            print("⚠️  Warning: Not running as root. Raw sockets may not work.")
            print("   Try: sudo python3 ot_traffic_generator.py")
        
    def create_realistic_ot_devices(self):
        """Create OT devices with vendor-specific MAC addresses"""
        devices = []
        
        # Vendor MAC prefixes (real OEMs)
        vendor_macs = {
            "Siemens": ["00:1B:1B", "00:0E:8C", "00:50:7F"],
            "Allen-Bradley": ["00:00:BC", "00:C0:F2", "00:A0:83"], 
            "Schneider": ["00:80:F4", "00:C0:B7", "00:14:EC"],
            "ABB": ["08:00:06", "00:20:B1", "00:50:C2"],
            "Honeywell": ["00:60:B0", "00:A0:2F", "00:E0:1E"],
            "Emerson": ["00:A0:5E", "00:50:4F", "00:C0:8F"],
            "GE": ["00:21:86", "00:A0:45", "08:00:46"],
            "Phoenix": ["00:0E:E6", "00:A0:A3", "00:60:65"],
            "Wago": ["00:30:DE", "00:C0:3D", "00:A0:1B"],
            "Beckhoff": ["00:01:05", "04:42:1A", "00:E0-18"]
        }
        
        def generate_mac(vendor):
            """Generate realistic MAC address for vendor"""
            prefix = random.choice(vendor_macs[vendor])
            suffix = f"{random.randint(0,255):02X}:{random.randint(0,255):02X}:{random.randint(0,255):02X}"
            return f"{prefix}:{suffix}"
        
        # Create PLCs with realistic industrial IP ranges
        plc_networks = ["10.2.44", "192.168.30", "172.16.100", "10.0.1"]
        for i in range(12):
            network = random.choice(plc_networks)
            ip = f"{network}.{random.randint(10, 50)}"
            vendor = random.choice(["Siemens", "Allen-Bradley", "Schneider"])
            mac = generate_mac(vendor)
            devices.append(OTDevice(
                f"PLC-{i+1}", ip, mac, "PLC", vendor, 
                ["modbus", "ethernet_ip"] if vendor == "Allen-Bradley" else ["modbus", "profinet"]
            ))
            
        # Create HMI stations
        hmi_networks = ["10.33.21", "192.168.40", "172.16.200"]
        for i in range(6):
            network = random.choice(hmi_networks)
            ip = f"{network}.{random.randint(10, 30)}"
            vendor = random.choice(["Siemens", "Allen-Bradley", "Schneider"])
            mac = generate_mac(vendor)
            devices.append(OTDevice(
                f"HMI-{i+1}", ip, mac, "HMI", vendor,
                ["ethernet_ip", "modbus"]
            ))
            
        # Create SCADA servers  
        scada_networks = ["172.16.22", "10.10.10", "192.168.50"]
        for i in range(4):
            network = random.choice(scada_networks)
            ip = f"{network}.{random.randint(10, 20)}"
            vendor = random.choice(["GE", "Honeywell", "Emerson"])
            mac = generate_mac(vendor)
            devices.append(OTDevice(
                f"SCADA-{i+1}", ip, mac, "SCADA", vendor,
                ["dnp3", "modbus", "iec61850"]
            ))
            
        # Create RTUs
        rtu_networks = ["10.2.44", "172.20.30", "192.168.60"]
        for i in range(10):
            network = random.choice(rtu_networks)
            ip = f"{network}.{random.randint(100, 150)}"
            vendor = random.choice(["ABB", "GE", "Schneider", "Emerson"])
            mac = generate_mac(vendor)
            devices.append(OTDevice(
                f"RTU-{i+1}", ip, mac, "RTU", vendor,
                ["dnp3", "modbus"]
            ))
            
        # Create Engineering Workstations
        eng_networks = ["10.50.50", "192.168.100"]
        for i in range(4):
            network = random.choice(eng_networks)
            ip = f"{network}.{random.randint(10, 20)}"
            vendor = "Generic"
            # Use generic PC MAC prefixes
            pc_macs = ["00:15:5D", "08:00:27", "00:0C:29", "00:50:56"]
            prefix = random.choice(pc_macs)
            suffix = f"{random.randint(0,255):02X}:{random.randint(0,255):02X}:{random.randint(0,255):02X}"
            mac = f"{prefix}:{suffix}"
            devices.append(OTDevice(
                f"ENG-{i+1}", ip, mac, "Engineering", vendor,
                ["ethernet_ip", "modbus", "profinet"]
            ))
            
        return devices
        
    def log(self, src_device, dst_device, protocol, action):
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {src_device.device_id}({src_device.ip}) -> {dst_device.device_id}({dst_device.ip}) [{protocol.upper()}]: {action}")
        
    def mac_to_bytes(self, mac_str):
        """Convert MAC string to bytes"""
        return bytes.fromhex(mac_str.replace(':', ''))
        
    def ip_to_bytes(self, ip_str):
        """Convert IP string to bytes"""
        return socket.inet_aton(ip_str)
        
    def calculate_checksum(self, data):
        """Calculate IP checksum"""
        if len(data) % 2:
            data += b'\x00'
        checksum = sum(struct.unpack('!%dH' % (len(data) // 2), data))
        checksum = (checksum >> 16) + (checksum & 0xFFFF)
        checksum += checksum >> 16
        return ~checksum & 0xFFFF
        
    def create_ethernet_frame(self, src_device, dst_device, payload, protocol_port):
        """Create complete Ethernet frame with IP/UDP headers"""
        
        # Ethernet Header (14 bytes)
        dst_mac = self.mac_to_bytes(dst_device.mac)
        src_mac = self.mac_to_bytes(src_device.mac)
        ethertype = struct.pack('!H', 0x0800)  # IPv4
        eth_header = dst_mac + src_mac + ethertype
        
        # IP Header (20 bytes)
        version_ihl = 0x45  # IPv4, header length 20
        tos = 0
        total_length = 20 + 8 + len(payload)  # IP + UDP + payload
        identification = random.randint(0, 65535)
        flags_fragment = 0x4000  # Don't fragment
        ttl = 64
        protocol = 17  # UDP
        src_ip = self.ip_to_bytes(src_device.ip)
        dst_ip = self.ip_to_bytes(dst_device.ip)
        
        # Create IP header without checksum
        ip_header_no_checksum = struct.pack('!BBHHHBBH4s4s',
                                           version_ihl, tos, total_length, identification,
                                           flags_fragment, ttl, protocol, 0,
                                           src_ip, dst_ip)
        
        # Calculate IP checksum
        ip_checksum = self.calculate_checksum(ip_header_no_checksum)
        ip_header = struct.pack('!BBHHHBBH4s4s',
                              version_ihl, tos, total_length, identification,
                              flags_fragment, ttl, protocol, ip_checksum,
                              src_ip, dst_ip)
        
        # UDP Header (8 bytes)
        src_port = random.randint(49152, 65535)
        dst_port = protocol_port
        udp_length = 8 + len(payload)
        udp_checksum = 0  # Optional for IPv4
        udp_header = struct.pack('!HHHH', src_port, dst_port, udp_length, udp_checksum)
        
        return eth_header + ip_header + udp_header + payload
        
    def send_raw_frame(self, frame):
        """Send raw Ethernet frame"""
        try:
            # Create raw socket
            sock = socket.socket(socket.AF_PACKET, socket.SOCK_RAW)
            sock.bind((self.interface, 0))
            sock.send(frame)
            sock.close()
            return True
        except PermissionError:
            # Fallback: use regular UDP socket (less realistic but works)
            return False
        except Exception as e:
            return False
            
    def modbus_communication(self, src_device, dst_device):
        """Generate realistic Modbus communication"""
        # Realistic Modbus scenarios based on device types
        if src_device.type == "HMI" and dst_device.type == "PLC":
            scenarios = [
                {"func": 3, "addr": 40001, "qty": 10, "desc": "Read Process Values"},
                {"func": 6, "addr": 40050, "qty": 1, "desc": "Write Setpoint"},
                {"func": 1, "addr": 10001, "qty": 16, "desc": "Read Output Status"},
            ]
        elif src_device.type == "SCADA":
            scenarios = [
                {"func": 3, "addr": 30001, "qty": 20, "desc": "Poll Analog Inputs"},
                {"func": 2, "addr": 10001, "qty": 32, "desc": "Read Digital Inputs"},
                {"func": 4, "addr": 30100, "qty": 8, "desc": "Read Input Registers"},
            ]
        else:
            scenarios = [
                {"func": 3, "addr": 40001, "qty": 5, "desc": "Read Holding Registers"},
                {"func": 1, "addr": 10001, "qty": 8, "desc": "Read Coils"},
            ]
            
        scenario = random.choice(scenarios)
        
        # Build Modbus TCP frame
        transaction_id = random.randint(1, 65535)
        protocol_id = 0
        length = 6
        unit_id = random.randint(1, 247)
        
        payload = struct.pack('>HHHBBHH',
                            transaction_id, protocol_id, length,
                            unit_id, scenario["func"], scenario["addr"], scenario["qty"])
        
        frame = self.create_ethernet_frame(src_device, dst_device, payload, 502)
        
        if self.send_raw_frame(frame):
            self.log(src_device, dst_device, "modbus", scenario["desc"])
        
    def ethernet_ip_communication(self, src_device, dst_device):
        """Generate realistic EtherNet/IP communication"""
        # EtherNet/IP scenarios
        if "Allen-Bradley" in [src_device.vendor, dst_device.vendor]:
            scenarios = [
                {"cmd": 0x006F, "service": 0x4C, "desc": "Read Tag", "tag": "ProductionCount"},
                {"cmd": 0x0070, "service": 0x4D, "desc": "Write Tag", "tag": "SetPoint_Temp"},
                {"cmd": 0x006F, "service": 0x01, "desc": "Get Attributes", "tag": "Identity"},
            ]
        else:
            scenarios = [
                {"cmd": 0x0065, "service": 0x00, "desc": "Register Session", "tag": ""},
                {"cmd": 0x006F, "service": 0x4C, "desc": "Read Data", "tag": "ProcessVar"},
                {"cmd": 0x0070, "service": 0x4D, "desc": "Write Data", "tag": "ControlWord"},
            ]
            
        scenario = random.choice(scenarios)
        session_handle = random.randint(1, 0xFFFFFFFF)
        
        # Build EtherNet/IP frame
        payload = struct.pack('<HHLLLQ', scenario["cmd"], 24, session_handle, 0, 0, 0)
        payload += struct.pack('<BB', scenario["service"], 0x00)
        
        # Add tag name if present
        if scenario["tag"]:
            tag_bytes = scenario["tag"].encode('ascii')[:16]
            payload += tag_bytes + b'\x00' * (16 - len(tag_bytes))
        else:
            payload += b'\x00' * 16
            
        frame = self.create_ethernet_frame(src_device, dst_device, payload, 44818)
        
        if self.send_raw_frame(frame):
            action = f"{scenario['desc']}"
            if scenario["tag"]:
                action += f" ({scenario['tag']})"
            self.log(src_device, dst_device, "ethernet/ip", action)
        
    def dnp3_communication(self, src_device, dst_device):
        """Generate realistic DNP3 communication"""
        # DNP3 scenarios based on device types
        if src_device.type == "SCADA" and dst_device.type == "RTU":
            scenarios = [
                {"func": 1, "obj": (1, 2), "desc": "Poll Binary Inputs"},
                {"func": 1, "obj": (30, 1), "desc": "Poll Analog Inputs"},
                {"func": 2, "obj": (12, 1), "desc": "Control Output"},
                {"func": 23, "obj": (0, 0), "desc": "Delay Measurement"},
            ]
        else:
            scenarios = [
                {"func": 1, "obj": (1, 2), "desc": "Read Binary Status"},
                {"func": 1, "obj": (40, 1), "desc": "Read Analog Outputs"},
                {"func": 13, "obj": (0, 0), "desc": "Cold Restart"},
            ]
            
        scenario = random.choice(scenarios)
        
        # Build DNP3 frame
        start_bytes = b'\x05\x64'
        length = random.randint(15, 25)
        control = random.choice([0x44, 0x64, 0x84])
        dest_addr = random.randint(1, 65519)
        src_addr = random.randint(1, 65519)
        
        payload = start_bytes + struct.pack('<BHHHH BB B',
                                          length, control, dest_addr, src_addr, 0x1234,
                                          0x40, 0x00, scenario["func"])
        
        # Add object header
        if scenario["obj"][0] > 0:
            payload += struct.pack('<BBB', scenario["obj"][0], scenario["obj"][1], 0x06)
            
        # Add data and CRC
        payload += bytes([random.randint(0, 255) for _ in range(random.randint(4, 12))])
        payload += struct.pack('<H', random.randint(0, 65535))
        
        frame = self.create_ethernet_frame(src_device, dst_device, payload, 20000)
        
        if self.send_raw_frame(frame):
            self.log(src_device, dst_device, "dnp3", scenario["desc"])
        
    def simulate_realistic_interactions(self):
        """Simulate realistic OT device interaction patterns"""
        while self.running:
            try:
                # Choose source device
                src_device = random.choice(self.devices)
                
                # Determine realistic targets based on device type and vendor
                if src_device.type == "HMI":
                    # HMI talks to PLCs, prefer same vendor
                    candidates = [d for d in self.devices if d.type == "PLC"]
                    same_vendor = [d for d in candidates if d.vendor == src_device.vendor]
                    dst_candidates = same_vendor if same_vendor else candidates
                    
                elif src_device.type == "SCADA":
                    # SCADA talks to RTUs and PLCs
                    dst_candidates = [d for d in self.devices if d.type in ["RTU", "PLC"]]
                    
                elif src_device.type == "Engineering":
                    # Engineering talks to PLCs and HMIs for configuration
                    dst_candidates = [d for d in self.devices if d.type in ["PLC", "HMI"]]
                    
                elif src_device.type == "PLC":
                    # PLCs can talk to other PLCs (interlocks) or respond to HMI/SCADA
                    dst_candidates = [d for d in self.devices if d.type in ["PLC", "HMI"]]
                    
                else:  # RTU
                    # RTUs mostly respond to SCADA
                    dst_candidates = [d for d in self.devices if d.type == "SCADA"]
                    
                if not dst_candidates:
                    dst_candidates = [d for d in self.devices if d != src_device]
                    
                dst_device = random.choice([d for d in dst_candidates if d != src_device])
                
                # Choose protocol based on device capabilities and vendors
                common_protocols = list(set(src_device.protocols) & set(dst_device.protocols))
                if not common_protocols:
                    common_protocols = src_device.protocols
                    
                protocol = random.choice(common_protocols)
                
                # Execute communication
                if protocol == "modbus":
                    self.modbus_communication(src_device, dst_device)
                elif protocol == "ethernet_ip":
                    self.ethernet_ip_communication(src_device, dst_device)
                elif protocol == "dnp3":
                    self.dnp3_communication(src_device, dst_device)
                    
            except Exception as e:
                pass
                
            # More realistic and faster timing based on device type
            if src_device.type in ["HMI", "Engineering"]:
                delay = random.uniform(0.1, 1.0)  # Very frequent user interactions
            elif src_device.type == "SCADA":
                delay = random.uniform(0.5, 2.0)  # Fast polling cycles
            elif src_device.type == "PLC":
                delay = random.uniform(0.2, 1.5)  # Real-time control
            else:  # RTU
                delay = random.uniform(1.0, 3.0)  # Still frequent but slower
                
            time.sleep(delay)
            
    def start_simulation(self):
        """Start the realistic OT network simulation"""
        print("🏭 Realistic OT Network Traffic Simulator")
        print(f"🔌 Interface: {self.interface}")
        print(f"🏷️  Devices: {len(self.devices)} industrial devices with vendor MACs")
        print("\n📋 Device Inventory by Vendor:")
        
        vendors = {}
        for device in self.devices:
            if device.vendor not in vendors:
                vendors[device.vendor] = []
            vendors[device.vendor].append(device.type)
            
        for vendor, types in vendors.items():
            type_counts = {}
            for t in types:
                type_counts[t] = type_counts.get(t, 0) + 1
            type_str = ", ".join([f"{count} {type}" for type, count in type_counts.items()])
            print(f"   {vendor}: {type_str}")
            
        print(f"\n🌐 Protocols: Modbus TCP, EtherNet/IP, DNP3")
        print("📡 Raw Ethernet frames with vendor-specific MAC addresses")
        print("🚀 Traffic generation started... Press Ctrl+C to stop\n")
        
        # Start simulation thread
        simulation_thread = threading.Thread(target=self.simulate_realistic_interactions)
        simulation_thread.daemon = True
        simulation_thread.start()
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n🛑 Stopping OT network simulation...")
            self.running = False

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Realistic OT Network Traffic Simulator')
    parser.add_argument('--interface', '-i', default="eth0",
                        help='Network interface to use (default: eth0)')
    
    args = parser.parse_args()
    
    simulator = OTNetworkSimulator(interface=args.interface)
    simulator.start_simulation()
