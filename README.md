# OT Network Traffic Simulator

A realistic Operational Technology (OT) network traffic generator for testing Network Detection and Response (NDR) systems, security tools, and network monitoring solutions.

## 🎯 Overview

This tool simulates authentic industrial network traffic by creating realistic device interactions using vendor-specific MAC addresses and industry-standard protocols. Perfect for testing cybersecurity tools in environments where real OT networks are not available.

## ✨ Features

- **Realistic Device Simulation**: Simulates 36+ industrial devices (PLCs, HMIs, SCADA, RTUs, Engineering Workstations)
- **Vendor-Specific MAC Addresses**: Uses authentic MAC prefixes from major OT vendors (Siemens, Allen-Bradley, Schneider Electric, ABB, GE, Honeywell, etc.)
- **Multiple Industrial Protocols**: 
  - Modbus TCP
  - EtherNet/IP
  - DNP3
- **Raw Ethernet Frame Generation**: Creates complete Layer 2 frames bypassing ARP requirements
- **Realistic Traffic Patterns**: Device interactions based on real-world industrial scenarios
- **Configurable Network Ranges**: Supports multiple industrial IP addressing schemes
- **High-Performance**: Generates intensive traffic suitable for stress testing

## 🏭 Simulated Device Types

| Device Type | Count | Typical Vendors | Protocols |
|-------------|-------|----------------|-----------|
| PLCs | 12 | Siemens, Allen-Bradley, Schneider | Modbus, EtherNet/IP, Profinet |
| HMIs | 6 | Siemens, Allen-Bradley, Schneider | EtherNet/IP, Modbus |
| SCADA Servers | 4 | GE, Honeywell, Emerson | DNP3, Modbus, IEC 61850 |
| RTUs | 10 | ABB, GE, Schneider, Emerson | DNP3, Modbus |
| Engineering Workstations | 4 | Generic PC | EtherNet/IP, Modbus, Profinet |

## 🚀 Quick Start

### Prerequisites

- Linux system (tested on Ubuntu/Debian)
- Python 3.6+
- Root privileges (for raw socket access)


## 📋 Usage

### Basic Usage
```bash
# Start simulation on default interface (eth0)
sudo python3 ot_traffic_generator.py

# Specify network interface
sudo python3 ot_traffic_generator.py --interface enp0s3

# Show help
python3 ot_traffic_generator.py --help
```

### Command Line Options

| Option | Description | Default |
|--------|-------------|---------|
| `--interface, -i` | Network interface to use | `eth0` |

### Example Output
```
🏭 Realistic OT Network Traffic Simulator
🔌 Interface: eth0
🏷️  Devices: 36 industrial devices with vendor MACs

📋 Device Inventory by Vendor:
   Siemens: 4 PLC, 2 HMI
   Allen-Bradley: 3 PLC, 2 HMI
   Schneider: 3 PLC, 1 HMI
   GE: 2 SCADA, 3 RTU
   Honeywell: 1 SCADA, 2 RTU

🌐 Protocols: Modbus TCP, EtherNet/IP, DNP3
📡 Raw Ethernet frames with vendor-specific MAC addresses
🚀 Traffic generation started... Press Ctrl+C to stop

[15:34:49] RTU-4(10.2.44.73) -> SCADA-1(172.16.22.50) [DNP3]: Poll Binary Inputs
[15:34:51] HMI-5(10.33.21.34) -> PLC-3(192.168.30.12) [ETHERNET/IP]: Read Tag (ProductionCount)
[15:34:52] SCADA-2(172.16.22.51) -> RTU-8(10.2.44.77) [DNP3]: Poll Analog Inputs
```

## 🔧 Technical Details

### Network Architecture
The simulator creates devices across multiple realistic industrial network segments:
- **PLC Networks**: 10.2.44.x, 192.168.30.x, 172.16.100.x, 10.0.1.x
- **HMI Networks**: 10.33.21.x, 192.168.40.x, 172.16.200.x
- **SCADA Networks**: 172.16.22.x, 10.10.10.x, 192.168.50.x
- **RTU Networks**: 10.2.44.x, 172.20.30.x, 192.168.60.x
- **Engineering Networks**: 10.50.50.x, 192.168.100.x

### Protocol Implementation

#### Modbus TCP
- Function codes: 1, 2, 3, 4, 5, 6, 15, 16
- Realistic register addressing (40001+, 30001+, 10001+)
- Transaction-based communication

#### EtherNet/IP
- Common Industrial Protocol (CIP) services
- Service codes: 0x4C (Read), 0x4D (Write), 0x01 (Get Attributes)
- Tag-based addressing with realistic tag names

#### DNP3
- Object variations for Binary/Analog I/O
- Control and polling operations
- Proper frame structure with CRC

### Vendor MAC Prefixes

The simulator uses authentic OUI (Organizationally Unique Identifier) prefixes from major industrial automation vendors:

- **Siemens**: 00:1B:1B, 00:0E:8C, 00:50:7F
- **Allen-Bradley**: 00:00:BC, 00:C0:F2, 00:A0:83
- **Schneider Electric**: 00:80:F4, 00:C0:B7, 00:14:EC
- **ABB**: 08:00:06, 00:20:B1, 00:50:C2
- **GE**: 00:21:86, 00:A0:45, 08:00:46
- **Honeywell**: 00:60:B0, 00:A0:2F, 00:E0:1E
- **Emerson**: 00:A0:5E, 00:50:4F, 00:C0:8F

## 🛡️ Security Testing Use Cases

This tool is designed for legitimate security testing and research purposes:

- **NDR System Testing**: Validate detection capabilities for industrial protocols
- **Network Monitoring**: Test monitoring tools with realistic OT traffic
- **ICS Security Research**: Analyze protocol behaviors and anomalies
- **Training Environments**: Create realistic scenarios for cybersecurity training
- **Penetration Testing**: Generate background traffic during security assessments

## ⚠️ Important Notes

- **Root Privileges Required**: Raw socket access requires root permissions
- **Network Impact**: Generates substantial network traffic - use responsibly
- **Testing Only**: Intended for testing and research environments only
- **No Real Devices**: Creates simulated traffic only, no actual device control

## 🐛 Troubleshooting

### Permission Denied
```bash
# Error: Permission denied
sudo python3 ot_traffic_generator.py
```

### No Traffic Visible in Wireshark
1. Ensure you're monitoring the correct interface
2. Check that the script is running with root privileges
3. Verify interface name with `ip addr show`

### High CPU Usage
This is normal - the simulator generates intensive traffic. Adjust timing parameters if needed.


## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## ⚖️ Legal Disclaimer

This tool is intended for legitimate security testing, research, and educational purposes only. Users are responsible for ensuring compliance with applicable laws and regulations. Do not use this tool against networks or systems without explicit permission.

## 🙏 Acknowledgments

- Industrial protocol specifications from respective standards organizations
- Vendor MAC address assignments from IEEE Registration Authority
- Industrial cybersecurity community for testing scenarios and feedback

## 📞 Support

If you encounter issues or have questions:
1. Check the [Issues](https://github.com/yourusername/ot-network-simulator/issues) page
2. Create a new issue with detailed information
3. Include system information and error messages

---

**⭐ If this tool helps your security research or testing, please consider giving it a star!**
