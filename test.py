import datetime
import netifaces as ni
import subprocess

print("test")
# time_stamp = None
class Test:
    # time_stamp = None
    def outter():
        
        time_stamp = None
        def set_time():
            if time_stamp is None:
                time_stamp = datetime.time()
        
        def unset_time():
            time_stamp = None
        
        def get_time():
            time_stamp = datetime.time()
            
        print(f'{locals}')
        print(f'{time_stamp=}')
        set_time()
        print(f'{time_stamp=}')
        unset_time() 
        print(f'{time_stamp=}')
        
    def write(file_content):
        # Define the content of the file
        # file_content = "This is the content of the file."

        # Specify the relative path of the file
        relative_path = "./test/example.txt"

        # Open the file in write mode ('w') using the relative path
        # This will create the file if it doesn't exist, or overwrite it if it does
        with open(relative_path, 'a') as file:
            file.write(file_content + "\n")

        print(f"File '{relative_path}' has been written to the relative path.")
        
    def read():
        # Specify the relative path of the file to read
        relative_path = "example.txt"
        # Open the file in read mode ('r') using the relative path
        try:
            with open(relative_path, 'r') as file:
                file_content = file.read()
                print(f"Content of '{relative_path}':\n{file_content}")
        except FileNotFoundError:
            print(f"File '{relative_path}' not found.")
            
        return file_content

    import subprocess

    def get_gateway_ip():
        try:
            result = subprocess.check_output(["netstat", "-nr"])
            lines = result.decode("utf-8").split("\n")
            for line in lines:
                if "default" in line:
                    parts = line.split()
                    if len(parts) > 1:
                        return parts[1]
        except Exception as e:
            print(f"Error: {e}")
            return None


    def get_default_gateway_linux():
        try:
            result = subprocess.check_output(["netstat", "-nr"])
            # result = subprocess.check_output(["ip", "route"])
            lines = result.decode("utf-8").split("\n")
            for line in lines:
                if "default via" in line:
                    return line.split()[2]
        except Exception as e:
            print(f"Error: {e}")
            return None




gateway_ip = Test.get_gateway_ip()
print(f"Default Gateway IP: {gateway_ip}")

    
# Test.outter()
# file_content = Test.read()       
# Test.write(file_content)
# Test.get_default_gateway_linux()