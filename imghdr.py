# Mock module for imghdr which was removed in Python 3.13
def what(file, h=None):
    if h is None:
        with open(file, 'rb') as f:
            h = f.read(32)
    if h.startswith(b'\xff\xd8'):
        return 'jpeg'
    elif h.startswith(b'\x89PNG\r\n\x1a\n'):
        return 'png'
    elif h.startswith(b'GIF87a') or h.startswith(b'GIF89a'):
        return 'gif'
    return None
