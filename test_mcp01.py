#!/usr/bin/env python
import sys
import os
import time
import threading

# Import MCP libraries
sys.path.append(os.path.dirname(__file__))
from mcp_1 import MCP23017 as MCP1  # Sensor 1-8
from mcp_2 import MCP23017 as MCP2  # Sensor 9-16
from mcp_3 import MCP23017 as MCP3  # Sensor check & system

class SensorControlSystem:
    def __init__(self):
        # Initialize MCPs
        print("Initializing MCP controllers...")
        try:
            self.mcp1 = MCP1(bus=3, address=0x26)  # Sensor 1-8
            self.mcp2 = MCP2(bus=3, address=0x23)  # Sensor 9-16  
            self.mcp3 = MCP3(bus=3, address=0x25)  # Sensor check
            print("All MCP controllers initialized successfully!")
        except Exception as e:
            print(f"Failed to initialize MCPs: {e}")
            raise
        
        # Setup pin configurations
        self.setup_mcp_pins()
        
        # Sensor status tracking
        self.sensor_status = {}
        self.previous_sensor_status = {}
        self.overcurrent_status = {}
        
        # System running flag
        self.running = False
        
    def setup_mcp_pins(self):
        """Configure all MCP pins with error handling and delays"""
        print("Configuring MCP pins...")
        
        def safe_set_pin(mcp, port, pin, mode, description):
            """Safely set pin mode with retry and delay"""
            max_retries = 3
            for attempt in range(max_retries):
                try:
                    mcp.set_pin_mode(port, pin, mode)
                    time.sleep(0.01)  # Small delay between operations
                    return True
                except OSError as e:
                    print(f"Retry {attempt+1}/{max_retries} for {description}: OSError {e}")
                    time.sleep(0.05)
                except Exception as e:
                    print(f"Error setting {description}: {e}")
                    if attempt == max_retries - 1:
                        raise
                    time.sleep(0.05)
            return False
        
        try:
            # MCP1 (0x26) - Sensors 1-8
            print("Configuring MCP1...")
            
            # Sensor enable pins (output)
            for i in range(4):
                safe_set_pin(self.mcp1, 'B', i, 0, f"sensor_en{i+1}")
                safe_set_pin(self.mcp1, 'A', 3-i, 0, f"sensor_en{8-i}")
            
            # Overcurrent pins (input)  
            for i in range(4):
                safe_set_pin(self.mcp1, 'B', 4+i, 1, f"over_current{i+1}")
                safe_set_pin(self.mcp1, 'A', 7-i, 1, f"over_current{8-i}")
            
            time.sleep(0.1)  # Delay between MCPs
            
            # MCP2 (0x23) - Sensors 9-16
            print("Configuring MCP2...")
            
            # Sensor enable pins (output)
            for i in range(4):
                safe_set_pin(self.mcp2, 'B', i, 0, f"sensor_en{i+9}")
                safe_set_pin(self.mcp2, 'A', 3-i, 0, f"sensor_en{16-i}")
            
            # Overcurrent pins (input)
            for i in range(4):
                safe_set_pin(self.mcp2, 'B', 4+i, 1, f"over_current{i+9}")
                safe_set_pin(self.mcp2, 'A', 7-i, 1, f"over_current{16-i}")
            
            time.sleep(0.1)  # Delay between MCPs
            
            # MCP3 (0x25) - Sensor detection
            print("Configuring MCP3...")
            
            # Sensor check pins (input)
            for i in range(8):
                safe_set_pin(self.mcp3, 'B', i, 1, f"sensor_check{i+1}")
            for i in range(4):
                safe_set_pin(self.mcp3, 'A', 3-i, 1, f"sensor_check{12-i}")
                
            # System LED (output)
            safe_set_pin(self.mcp3, 'A', 7, 0, "system_LED")
            
            # Jumper mode pins (input)
            for i in range(3):
                safe_set_pin(self.mcp3, 'A', 6-i, 1, f"jumper_mode{i+1}")
            
            print("Pin configuration completed!")
            
        except Exception as e:
            print(f"Failed to configure pins: {e}")
            raise
    
    def turn_on_all_sensors(self):
        """Turn ON all sensor power supplies"""
        print("Turning ON all sensor power supplies...")
        
        # MCP1 - Sensors 1-8
        for i in range(4):
            self.mcp1.write_pin('B', i, 0)  # sensor_en1-4
            self.mcp1.write_pin('A', 3-i, 0)  # sensor_en5-8
            
        # MCP2 - Sensors 9-16
        for i in range(4):
            self.mcp2.write_pin('B', i, 0)  # sensor_en9-12
            self.mcp2.write_pin('A', 3-i, 0)  # sensor_en13-16
            
        print("All sensors powered ON!")
        
    def turn_on_sensor(self, sensor_num):
        """Turn ON specific sensor power supply - Correct pin mapping"""
        print(f"Turning ON sensor {sensor_num}")
        
        if sensor_num == 1:
            self.mcp1.write_pin('B', 0, 0)  # sensor_en1 = MCP1.B0
            print("   MCP1.B0 = 0 (ON) [Port 1]")
        elif sensor_num == 2:
            self.mcp1.write_pin('B', 1, 0)  # sensor_en2 = MCP1.B1
            print("   MCP1.B1 = 0 (ON) [Port 2]")
        elif sensor_num == 3:
            self.mcp1.write_pin('B', 2, 0)  # sensor_en3 = MCP1.B2
            print("   MCP1.B2 = 0 (ON) [Port 3]")
        elif sensor_num == 4:
            self.mcp1.write_pin('B', 3, 0)  # sensor_en4 = MCP1.B3
            print("   MCP1.B3 = 0 (ON) [Port 4]")
        elif sensor_num == 5:
            self.mcp1.write_pin('A', 0, 0)  # sensor_en5 = MCP1.A0 
            print("   MCP1.A0 = 0 (ON) [Port 5]")
        elif sensor_num == 6:
            self.mcp1.write_pin('A', 1, 0)  # sensor_en6 = MCP1.A1 
            print("   MCP1.A1 = 0 (ON) [Port 6]")
        elif sensor_num == 7:
            self.mcp1.write_pin('A', 2, 0)  # sensor_en7 = MCP1.A2
            print("   MCP1.A2 = 0 (ON) [Port 7]")
        elif sensor_num == 8:
            self.mcp1.write_pin('A', 3, 0)  # sensor_en8 = MCP1.A3
            print("   MCP1.A3 = 0 (ON) [Port 8]")
        elif sensor_num == 9:
            self.mcp2.write_pin('B', 0, 0)
            print("   MCP1.A0 = 0 (ON) [Port 9]")
        elif sensor_num == 10:
            self.mcp2.write_pin('B', 1, 0) 
            print("   MCP1.A1 = 0 (ON) [Port 10]")
        elif sensor_num == 11:
            self.mcp1.write_pin('B', 2, 0) 
            print("   MCP1.A2 = 0 (ON) [Port 11]")
        elif sensor_num == 12:
            self.mcp1.write_pin('B', 3, 0) 
            print("   MCP1.A3 = 0 (ON) [Port 12]")
        else:
            print(f"❌ Port {sensor_num} not supported")
            
    def turn_off_sensor(self, sensor_num):
        """Turn OFF specific sensor power supply - Direct pin mapping"""
        print(f"Turning OFF sensor {sensor_num}")
        
        # 🔧 เขียนแบบตรงไปตรงมา ไม่คำนวณ
        if sensor_num == 1:
            self.mcp1.write_pin('B', 0, 1)  # sensor_en1 = MCP1.B0
            print("   MCP1.B0 = 1 (OFF) [Port 1]")
        elif sensor_num == 2:
            self.mcp1.write_pin('B', 1, 1)  # sensor_en2 = MCP1.B1
            print("   MCP1.B1 = 1 (OFF) [Port 2]")
        elif sensor_num == 3:
            self.mcp1.write_pin('B', 2, 1)  # sensor_en3 = MCP1.B2
            print("   MCP1.B2 = 1 (OFF) [Port 3]")
        elif sensor_num == 4:
            self.mcp1.write_pin('B', 3, 1)  # sensor_en4 = MCP1.B3
            print("   MCP1.B3 = 1 (OFF) [Port 4]")
        elif sensor_num == 5:
            self.mcp1.write_pin('A', 0, 1)  # sensor_en5 = MCP1.A3
            print("   MCP1.A3 = 1 (OFF) [Port 5]")
        elif sensor_num == 6:
            self.mcp1.write_pin('A', 1, 1)  # sensor_en6 = MCP1.A2
            print("   MCP1.A2 = 1 (OFF) [Port 6]")
        elif sensor_num == 7:
            self.mcp1.write_pin('A', 2, 1)  # sensor_en7 = MCP1.A1
            print("   MCP1.A1 = 1 (OFF) [Port 7]")
        elif sensor_num == 8:
            self.mcp1.write_pin('A', 3, 1)  # sensor_en8 = MCP1.A0
            print("   MCP1.A0 = 1 (OFF) [Port 8]")
        elif sensor_num == 9:
            self.mcp2.write_pin('B', 0, 1)  # sensor_en9 = MCP2.B0
            print("   MCP2.B0 = 1 (OFF) [Port 9]")
        elif sensor_num == 10:
            self.mcp2.write_pin('B', 1, 1)  # sensor_en10 = MCP2.B1
            print("   MCP2.B1 = 1 (OFF) [Port 10]")
        elif sensor_num == 11:
            self.mcp2.write_pin('B', 2, 1)  # sensor_en11 = MCP2.B2
            print("   MCP2.B2 = 1 (OFF) [Port 11]")
        elif sensor_num == 12:
            self.mcp2.write_pin('B', 3, 1)  # sensor_en12 = MCP2.B3
            print("   MCP2.B3 = 1 (OFF) [Port 12]")
        else:
            print(f"❌ Port {sensor_num} not supported")
    
    def check_overcurrent(self):
        """Check overcurrent status for all MCPs - Show only overcurrent events"""
        # ไม่ต้อง print "Checking overcurrent status..." ทุกครั้ง
        
        # Direct pin mapping สำหรับ overcurrent ทั้งหมด
        overcurrent_pins = {
            # MCP1 - Ports 1-8
            1: ('mcp1', 'B', 4),   # over_current1 = MCP1.B4
            2: ('mcp1', 'B', 5),   # over_current2 = MCP1.B5
            3: ('mcp1', 'B', 6),   # over_current3 = MCP1.B6
            4: ('mcp1', 'B', 7),   # over_current4 = MCP1.B7
            5: ('mcp1', 'A', 4),   # over_current5 = MCP1.A4
            6: ('mcp1', 'A', 5),   # over_current6 = MCP1.A5
            7: ('mcp1', 'A', 6),   # over_current7 = MCP1.A6
            8: ('mcp1', 'A', 7),   # over_current8 = MCP1.A7
            
            # MCP2 - Ports 9-12
            9:  ('mcp2', 'B', 4),  # over_current9  = MCP2.B4
            10: ('mcp2', 'B', 5),  # over_current10 = MCP2.B5
            11: ('mcp2', 'B', 6),  # over_current11 = MCP2.B6
            12: ('mcp2', 'B', 7),  # over_current12 = MCP2.B7
        }
        
        # เช็คทีละ port
        for port, (mcp_name, port_letter, pin) in overcurrent_pins.items():
            try:
                # อ่านค่าจาก MCP ที่เหมาะสม
                if mcp_name == 'mcp1':
                    status = self.mcp1.read_pin(port_letter, pin)
                elif mcp_name == 'mcp2':
                    status = self.mcp2.read_pin(port_letter, pin)
                else:
                    continue  # skip ถ้าไม่รู้จัก MCP
                    
                # 0 = fault (overcurrent), 1 = normal  
                self.overcurrent_status[port] = (status == 0)  # True = มี fault
                
                # 🔧 แสดงเฉพาะตอนมี overcurrent เท่านั้น
                if status == 0:
                    print(f"⚠️  OVERCURRENT DETECTED! Port {port} ({mcp_name.upper()}.{port_letter}{pin})")
                    # Auto turn off sensor เมื่อมี overcurrent
                    self.turn_off_sensor(port)
                    print(f"🔌 Port {port} automatically turned OFF due to overcurrent")
                
                # ไม่แสดงอะไรเมื่อปกติ (status == 1)
                    
            except Exception as e:
                print(f"❌ Error checking overcurrent port {port}: {e}")
                # ถ้าอ่านไม่ได้ ให้ถือว่าปกติ
                self.overcurrent_status[port] = False


    
    def check_sensor_connection(self):
        """Check which sensors are connected"""
        connected_sensors = []
        disconnected_sensors = []
        
        # Check sensors 1-8 (Port B)
        for i in range(8):
            sensor_num = i + 1
            status = self.mcp3.read_pin('B', i)  # sensor_check1-8
            self.sensor_status[sensor_num] = status
            
            # Check for changes
            if sensor_num not in self.previous_sensor_status:
                self.previous_sensor_status[sensor_num] = status
                
            if status != self.previous_sensor_status[sensor_num]:
                if status == 0:  # Connected (assuming 1 = connected)
                    connected_sensors.append(sensor_num)
                    print(f"✓ Sensor {sensor_num} CONNECTED")
                else:  # Disconnected
                    disconnected_sensors.append(sensor_num)
                    print(f"✗ Sensor {sensor_num} DISCONNECTED")
                
                self.previous_sensor_status[sensor_num] = status
        
        # Check sensors 9-12 (Port A, pins 0-3)
        for i in range(4):
            sensor_num = i + 9
            status = self.mcp3.read_pin('A', 3-i)  # sensor_check9-12
            self.sensor_status[sensor_num] = status
            
            # Check for changes
            if sensor_num not in self.previous_sensor_status:
                self.previous_sensor_status[sensor_num] = status
                
            if status != self.previous_sensor_status[sensor_num]:
                if status == 1:  # Connected
                    connected_sensors.append(sensor_num)
                    print(f"✓ Sensor {sensor_num} CONNECTED")
                else:  # Disconnected
                    disconnected_sensors.append(sensor_num)
                    print(f"✗ Sensor {sensor_num} DISCONNECTED")
                
                self.previous_sensor_status[sensor_num] = status
        
        return connected_sensors, disconnected_sensors
    
    def test_sensor_detection_values(self):
        """Test function to check what values sensor_check pins return"""
        print("\n=== SENSOR DETECTION VALUE TEST ===")
        print("Please connect/disconnect sensors to see the values change")
        print("Press Ctrl+C to stop the test\n")
        
        try:
            while True:
                print("Current sensor_check values:")
                
                # Check sensors 1-8
                for i in range(8):
                    sensor_num = i + 1
                    value = self.mcp3.read_pin('B', i)
                    print(f"Sensor {sensor_num:2d}: {value}", end="  ")
                    if i == 3:  # New line every 4 sensors
                        print()
                
                print()
                
                # Check sensors 9-12
                for i in range(4):
                    sensor_num = i + 9
                    value = self.mcp3.read_pin('A', 3-i)
                    print(f"Sensor {sensor_num:2d}: {value}", end="  ")
                
                print("\n" + "-"*50)
                time.sleep(1)
                
        except KeyboardInterrupt:
            print("\nTest completed!")

    def activate_sensor(self, sensor_num):
        """เปิดใช้งานเซนเซอร์ทีละตัว หากมีการเสียบและไม่มี overcurrent"""
        
        # ตรวจสอบการเสียบ sensor
        if sensor_num <= 8:
            port = 'B' if sensor_num <= 4 else 'A'
            pin = sensor_num - 1 if sensor_num <= 4 else 8 - sensor_num
            check_val = self.mcp3.read_pin('B', pin)  # sensor_check1–8
        elif 9 <= sensor_num <= 12:
            pin = 12 - sensor_num
            check_val = self.mcp3.read_pin('A', pin)  # sensor_check9–12
        else:
            print(f"Sensor {sensor_num} not supported for check.")
            return False
        
        if check_val != 1:
            print(f"Sensor {sensor_num} not connected.")
            return False
        
        # ตรวจสอบ overcurrent
        if sensor_num <= 8:
            if sensor_num <= 4:
                oc = self.mcp1.read_pin('B', 4 + (sensor_num - 1))
            else:
                oc = self.mcp1.read_pin('A', 7 - (sensor_num - 5))
        elif 9 <= sensor_num <= 12:
            if sensor_num <= 12:
                oc = self.mcp2.read_pin('B', 4 + (sensor_num - 9))
            else:
                oc = self.mcp2.read_pin('A', 7 - (sensor_num - 13))
        else:
            print(f"Sensor {sensor_num} not supported for overcurrent.")
            return False
        
        if oc == 0:
            print(f"Sensor {sensor_num} has overcurrent!")
            self.turn_off_sensor(sensor_num)
            return False
        
        # เปิด sensor
        if sensor_num <= 8:
            if sensor_num <= 4:
                self.mcp1.write_pin('B', sensor_num - 1, 0)
            else:
                self.mcp1.write_pin('A', 8 - sensor_num, 0)
        elif sensor_num <= 12:
            if sensor_num <= 12:
                self.mcp2.write_pin('B', sensor_num - 9, 0)
            else:
                self.mcp2.write_pin('A', 16 - sensor_num, 0)

        print(f"Sensor {sensor_num} activated successfully.")
        return True
    
    def read_jumper_mode(self):
        """Read jumper mode settings"""
        mode1 = self.mcp3.read_pin('A', 6)  # jumper_mode1
        mode2 = self.mcp3.read_pin('A', 5)  # jumper_mode2
        mode3 = self.mcp3.read_pin('A', 4)  # jumper_mode3
        return mode1, mode2, mode3
    
    def system_led_blink(self, times=3):
        """Blink system LED"""
        for _ in range(times):
            self.mcp3.write_pin('A', 7, 1)
            time.sleep(0.2)
            self.mcp3.write_pin('A', 7, 0)
            time.sleep(0.2)
    
    def monitoring_loop(self):
        """Main monitoring loop"""
        print("Starting monitoring loop...")
        self.mcp3.write_pin('A', 7, 1)  # Turn on system LED
        
        while self.running:
            try:
                # Check overcurrent
                overcurrent_list = self.check_overcurrent()
                if overcurrent_list:
                    for sensor in overcurrent_list:
                        print(f" OVERCURRENT DETECTED: Sensor {sensor}")
                
                # Check sensor connections
                connected, disconnected = self.check_sensor_connection()
                
                # Brief delay
                time.sleep(0.5)
                
            except Exception as e:
                print(f"Error in monitoring loop: {e}")
                break
    
    def start_system(self):
        """Start the sensor control system"""
        print("\n Starting Sensor Control System")
        print("=" * 50)
        
        # Read jumper mode
        mode = self.read_jumper_mode()
        print(f"Jumper Mode: {mode[0]}-{mode[1]}-{mode[2]}")
        
        # System LED blink to indicate startup
        self.system_led_blink(3)
        
        # Turn on all sensors
        self.turn_on_all_sensors()
        
        # Start monitoring
        self.running = True
        monitor_thread = threading.Thread(target=self.monitoring_loop)
        monitor_thread.daemon = True
        monitor_thread.start()
        
        return monitor_thread
    
    def stop_system(self):
        """Stop the system gracefully"""
        print("\n Stopping Sensor Control System")
        self.running = False
        
        # Turn off system LED
        self.mcp3.write_pin('A', 7, 0)
        
        # Clean up
        self.mcp1.cleanup()
        self.mcp2.cleanup()
        self.mcp3.cleanup()
        
        print("System stopped successfully!")