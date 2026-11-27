from struct import pack, unpack
import socket
from ipaddress import IPv4Address, IPv6Address

from pysandesh.protocol.TProtocol import TProtocolBase
from pysandesh.protocol.TProtocol import TProtocolException
from pysandesh.protocol.TProtocol import TType


class TBinaryProtocol2(TProtocolBase):
    """Binary implementation of the Thrift protocol driver."""

    VERSION_MASK = 0xFFFF0000
    VERSION_1 = 0x80010000

    def __init__(self, trans, strictRead=False, strictWrite=True):
        super().__init__(trans)
        self.strictRead = strictRead
        self.strictWrite = strictWrite

    def writeMessageBegin(self, name, type, seqid):
        if self.strictWrite:
            total_len = self.writeI32(TBinaryProtocol2.VERSION_1 | type)
            total_len += self.writeString(name)
            total_len += self.writeI32(seqid)
        else:
            total_len = self.writeString(name)
            total_len += self.writeByte(type)
            total_len += self.writeI32(seqid)
        return total_len

    def writeMessageEnd(self):
        return 0

    def writeStructBegin(self, name):
        return self.writeString(name)

    def writeStructEnd(self):
        return 0

    def writeSandeshBegin(self, name):
        return self.writeString(name)

    def writeSandeshEnd(self):
        return 0

    def writeFieldBegin(self, name, type, id, annotations):
        total_len = self.writeByte(type)
        total_len += self.writeI16(id)
        return total_len

    def writeFieldEnd(self):
        return 0

    def writeFieldStop(self):
        return self.writeByte(TType.STOP)

    def writeMapBegin(self, ktype, vtype, size):
        total_len = self.writeByte(ktype)
        total_len += self.writeByte(vtype)
        total_len += self.writeI32(size)
        return total_len

    def writeMapEnd(self):
        return 0

    def writeListBegin(self, etype, size):
        total_len = self.writeByte(etype)
        total_len += self.writeI32(size)
        return total_len

    def writeListEnd(self):
        return 0

    def writeSetBegin(self, etype, size):
        total_len = self.writeByte(etype)
        total_len += self.writeI32(size)
        return total_len

    def writeSetEnd(self):
        return 0

    def writeBool(self, bool):
        val = 1 if bool is True else 0
        self.writeByte(val)
        return 1

    def writeByte(self, byte):
        buff = pack("!B", byte)
        self.trans.write(buff)
        return 1

    def writeI16(self, i16):
        buff = pack("!h", i16)
        self.trans.write(buff)
        return 2

    def writeI32(self, i32):
        buff = pack("!i", i32)
        self.trans.write(buff)
        return 4

    def writeI64(self, i64):
        buff = pack("!q", i64)
        self.trans.write(buff)
        return 8

    def writeU16(self, u16):
        buff = pack("!H", u16)
        self.trans.write(buff)
        return 2

    def writeU32(self, u32):
        buff = pack("!I", u32)
        self.trans.write(buff)
        return 4

    def writeU64(self, u64):
        buff = pack("!Q", u64)
        self.trans.write(buff)
        return 8

    def writeIPV4(self, ip4):
        buff = pack("!I", ip4)
        self.trans.write(buff)
        return 4

    def writeIPADDR(self, ipaddress: IPv4Address | IPv6Address):
        if ipaddress.version == 4:
            total_len = self.writeByte(socket.AF_INET)
            self.trans.write(ipaddress.packed)
            return total_len + 4
        if ipaddress.version == 6:
            self.writeByte(socket.AF_INET6)
            self.trans.write(ipaddress.packed)
            return total_len + 16
        return -1

    def writeDouble(self, double):
        buff = pack("!d", double)
        self.trans.write(buff)
        return 8

    def writeString(self, str):
        str_len = len(str)
        total_len = self.writeI32(str_len)
        self.trans.write(str)
        return total_len + str_len

    def writeXML(self, str):
        self.writeI32(len(str))
        return self.trans.write(str)

    def writeUUID(self, str):
        return super().writeString(str)

    def writeContainerElementBegin(self):
        return 0

    def writeContainerElementEnd(self):
        return 0

    def readMessageBegin(self):
        total_len = 0
        sz = self.readI32()
        total_len += sz

        if sz < 0:
            version = sz & TBinaryProtocol2.VERSION_MASK
            if version != TBinaryProtocol2.VERSION_1:
                raise TProtocolException(
                    type=TProtocolException.BAD_VERSION,
                    message="Bad version in readMessageBegin: %d" % sz,
                )
            type = sz & TBinaryProtocol2.TYPE_MASK
            len, name = self.readString()
            total_len += len

            len, seqid = self.readI32()
            total_len += len
        else:
            if self.strictRead:
                raise TProtocolException(
                    type=TProtocolException.BAD_VERSION,
                    message="No protocol version header",
                )
            len, name = self.readString(sz)
            len, type = self.readByte()
            len, seqid = self.readI32()
        return (total_len, name, type, seqid)

    def readMessageEnd(self):
        return 0

    def readStructBegin(self):
        return self.readString()[0]

    def readStructEnd(self):
        return 0

    def readSandeshBegin(self):
        return self.readString()

    def readSandeshEnd(self):
        return 0

    def readFieldBegin(self):
        total_len = 0

        len, type = self.readByte()
        total_len += len

        if type == TType.STOP:
            return (total_len, None, type, 0)
        len, id_ = self.readI16()
        total_len += len

        return (total_len, None, type, id_)

    def readFieldEnd(self):
        return 0

    def readMapBegin(self):
        total_len = 0

        len, ktype = self.readByte()
        total_len += len

        len, vtype = self.readByte()
        total_len += len

        len, size = self.readI32()
        total_len += len

        return (len, ktype, vtype, size)

    def readMapEnd(self):
        return 0

    def readListBegin(self):
        total_len = 0

        len, etype = self.readByte()
        total_len += len

        len, size = self.readI32()
        total_len += len

        if size is None:
            size = 0

        return (total_len, etype, size)

    def readListEnd(self):
        return 0

    def readSetBegin(self):
        total_len = 0

        len, etype = self.readByte()
        total_len += len

        len, size = self.readI32()
        total_len += len

        if size is None:
            size = 0

        return (len, etype, size)

    def readSetEnd(self):
        return 0

    def readBool(self):
        len, byte = self.readByte()
        return (len, False if byte == 0 else True)

    def readByte(self):
        buff = self.trans.readAll(1)
        if buff is None:
            return (-1, None)
        (val,) = unpack("!b", buff)
        return (1, val)

    def readI16(self):
        buff = self.trans.readAll(2)
        if buff is None:
            return (-1, None)
        (val,) = unpack("!h", buff)
        return (2, val)

    def readI32(self):
        buff = self.trans.readAll(4)
        if buff is None:
            return (-1, None)
        (val,) = unpack("!i", buff)
        return (4, val)

    def readI64(self):
        buff = self.trans.readAll(8)
        if buff is None:
            return (-1, None)
        (val,) = unpack("!q", buff)
        return (8, val)

    def readU16(self):
        buff = self.trans.readAll(2)
        if buff is None:
            return (-1, None)
        (val,) = unpack("!h", buff)
        return (2, val)

    def readU32(self):
        buff = self.trans.readAll(4)
        if buff is None:
            return (-1, None)
        (val,) = unpack("!i", buff)
        return (4, val)

    def readU64(self):
        buff = self.trans.readAll(8)
        if buff is None:
            return (-1, None)
        (val,) = unpack("!q", buff)
        return (8, val)

    def readDouble(self):
        buff = self.trans.readAll(8)
        if buff is None:
            return (-1, None)
        (val,) = unpack("!d", buff)
        return (8, val)

    def readString(self):
        total_len = 0

        len, str_len = self.readI32()
        if str_len is None:
            str_len = 0
        total_len += len

        string = self.trans.readAll(str_len)
        total_len += str_len
        return (total_len, string)

    def readXML(self):
        total_len = 0

        len, str_len = self.readI32()
        total_len += len

        str = self.trans.readAll(str_len)
        total_len + str_len
        return (len, str)

    def readContainerElementBegin(self):
        return 0

    def readContainerElementEnd(self):
        return 0

    def peekString(self):
        total_len, string = self.readString()
        self.trans._buffer.seek(-total_len, 1)
        return (total_len, string)
