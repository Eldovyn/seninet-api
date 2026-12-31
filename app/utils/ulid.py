import time
from datetime import datetime
from typing import Optional, Union
import ulid


def generate_ulid(
    timestamp: Optional[
        Union[int, float, str, bytes, bytearray, memoryview, datetime]
    ] = None,
) -> str:
    has_module_new = callable(getattr(ulid, "new", None))
    has_from_timestamp = callable(getattr(ulid, "from_timestamp", None))

    if timestamp is None:
        if has_module_new:
            return str(ulid.new())
        if has_from_timestamp:
            return str(ulid.from_timestamp(time.time()))
        return str(ulid.ULID())

    if isinstance(timestamp, memoryview):
        timestamp = timestamp.tobytes()
    if isinstance(timestamp, bytearray):
        timestamp = bytes(timestamp)

    if has_from_timestamp:
        try:
            return str(ulid.from_timestamp(timestamp))
        except TypeError:
            pass

    ulid_cls = getattr(ulid, "ULID", None)
    if ulid_cls is not None:
        if isinstance(timestamp, datetime) and hasattr(ulid_cls, "from_datetime"):
            return str(ulid_cls.from_datetime(timestamp))
        if hasattr(ulid_cls, "from_timestamp"):
            return str(ulid_cls.from_timestamp(timestamp))

    return str(ulid.new())
