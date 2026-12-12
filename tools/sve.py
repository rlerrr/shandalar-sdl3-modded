"""Convert a Shandalar adventure checkpoint to or from Protobuf JSON."""
import argparse
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

from google.protobuf import descriptor_pb2, descriptor_pool, json_format, message_factory
from google.protobuf.message import DecodeError
from grpc_tools import protoc

HEADER = b"SHANDSVE\x01\x00\x00\x00"
SCHEMA = Path(__file__).resolve().parents[1] / "src/shandalar/save/adventure.proto"


def adventure():
    with TemporaryDirectory() as temp:
        descriptor = Path(temp) / "adventure.pb"
        if protoc.main(["protoc", f"-I{SCHEMA.parent}", f"--descriptor_set_out={descriptor}", str(SCHEMA)]):
            raise ValueError("Unable to compile adventure.proto")
        files = descriptor_pb2.FileDescriptorSet.FromString(descriptor.read_bytes())
    pool = descriptor_pool.DescriptorPool()
    pool.Add(files.file[0])
    return message_factory.GetMessageClass(pool.FindMessageTypeByName("sve.Adventure"))()


def convert(mode, source):
    save = adventure()
    if mode == "encode":
        json_format.Parse(source.read_text(encoding="utf-8"), save)
        if len(save.map) != 64000 or len(save.portrait) != 46920:
            raise ValueError("Missing or incorrectly sized map or portrait")
        return HEADER + save.SerializeToString()
    data = source.read_bytes()
    if not data.startswith(HEADER):
        raise ValueError("Unsupported Shandalar save header")
    save.ParseFromString(data[len(HEADER):])
    return (json_format.MessageToJson(save, preserving_proto_field_name=True) + "\n").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("decode", "encode"))
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    try:
        if args.source.resolve() == args.destination.resolve():
            parser.error("Choose a different output path")
        data = convert(args.mode, args.source)
        with NamedTemporaryFile(dir=args.destination.parent, delete=False) as output:
            temp = Path(output.name)
        try:
            temp.write_bytes(data)
            temp.replace(args.destination)
        finally:
            temp.unlink(missing_ok=True)
    except (OSError, ValueError, DecodeError, json_format.ParseError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
