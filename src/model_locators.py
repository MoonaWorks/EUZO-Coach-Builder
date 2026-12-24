"""Read locator names and hooks from an SCS geometry file."""
import struct

def locator_hooks(data):
    header = struct.unpack_from('<28i', data)
    if data[:4] != bytes((21, 103, 109, 80)):
        raise ValueError('Unsupported PMG version')
    start, end, strings, size = header[20:24]
    if not 0 <= start <= end <= strings <= strings + size <= len(data):
        raise ValueError('Invalid PMG locator section')
    if header[5] < 0 or start + header[5] * 44 > end:
        raise ValueError('Invalid PMG locator count')
    names = '_0123456789abcdefghijklmnopqrstuvwxyz_'
    hooks = []
    for index in range(header[5]):
        address = start + index * 44
        token, = struct.unpack_from('<Q', data, address)
        letters = []
        while token:
            token, remainder = divmod(token, 38)
            letters.append(names[remainder])
        relative, = struct.unpack_from('<i', data, address + 40)
        if relative == -1:
            hook = None
        else:
            if not 0 <= relative < size:
                raise ValueError('Invalid PMG locator hook offset')
            string = data[strings + relative:strings + size]
            hook, zero, _ = string.partition(bytes(1))
            if not zero:
                raise ValueError('Unterminated PMG locator hook')
            hook = hook.decode('utf-8')
        hooks.append((''.join(letters), hook))
    return hooks


