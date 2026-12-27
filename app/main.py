import dataclasses
import socket
import struct

# this decorator make it so i dont need to define an init function

@dataclasses.dataclass

class DnsHeader:
    id: int = 1234
    qr: int = 1
    opcode: int = 0
    aa: int = 0
    tc: int = 0
    rd: int = 0
    ra: int = 0
    z: int = 0
    rcode: int = 0
    qdcount: int = 0
    ancount: int = 0
    nscount: int = 0
    arcount: int = 0
    # dont know what this does
    def encode(self) -> bytes:
        byte3_integer = (
            (self.qr << 7)
            + (self.opcode << 3)
            + (self.aa << 2)
            + (self.tc << 1)
            + self.rd
        )

        byte4_integer = (self.ra << 7) + (self.z << 4) + self.rcode

        return struct.pack(
            ">HBBHHHH",
            self.id,
            byte3_integer,
            byte4_integer,
            self.qdcount,
            self.ancount,
            self.nscount,
            self.arcount,
        )

@dataclasses.dataclass
class DnsAnswer:
    type: int = 1
    dclass: int = 1
    ttl: int = 60
    length: int = 4

    def encode(self) -> bytes:
        return struct.pack(
            ">HHIH",
            self.type,
            self.dclass,
            self.ttl,
            self.length
        )



def main() -> None:
    udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp_socket.bind(("127.0.0.1", 2053))

    while True:
        try:
            buf, source = udp_socket.recvfrom(512)

            # Extract original DNS transaction ID 
            buf_id = struct.unpack(">H", buf[:2])[0]

            #Extract original DNS header FLags
            buf_flags = struct.unpack(">H",buf[2:4])[0]
            buf_opcode = (buf_flags >> 11) & 0xF
            buf_rd = (buf_flags >> 8)  & 0x1
            buf_rcode  = buf_flags & 0xF


            # DNS answer data: 8.8.8.8
            aName = b'\xc0\x0c'
            aData = socket.inet_aton("8.8.8.8")

            response = (
                DnsHeader(
                    id=buf_id,
                    qdcount=1,
                    ancount=1,
                    rd=buf_rd,
                    opcode=buf_opcode,
                    rcode=4
                    
                ).encode()
                + buf[12:]
                + aName
                + DnsAnswer(length=len(aData)).encode()
                + aData
            )

            udp_socket.sendto(response, source)

        except Exception as e:
            print(f"Error receiving data: {e}")
            break


if __name__ == "__main__":
    main()