import socket


def main():
    udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp_socket.bind(("127.0.0.1", 2053))
  
    while True:
        try:
            buf, source = udp_socket.recvfrom(512)
            header = b"\x04\xd2\x80" + (b"\x00" * 9) 
            header = buf [0:2] + header[2:]
            header = header[0:4] + b"\x00\x01" + header[6:]
            question = buf[12:] 
           
            response = header + question
            udp_socket.sendto(response, source)
        except Exception as e:
            print(f"Error receiving data: {e}")
            break


if __name__ == "__main__":
    main()
