from virtual_mouse import VirtualMouse

if __name__ == "__main__":
    print("Starting AI Virtual Mouse...")
    vm = VirtualMouse(use_ip_cam=False)  # set True if using ESP32-CAM stream
    vm.run()


