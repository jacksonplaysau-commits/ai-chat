"""Basic offline voice (eSpeak NG) that installs from pip alone: used when the Kokoro voice model can't be downloaded."""
import ctypes, os
import numpy as np

_lib = None; _sr = 22050

def _init(voice="en-us", rate=150, pitch=45):
    global _lib, _sr
    if _lib: return
    import espeakng_loader as E
    data = E.get_data_path()
    _lib = ctypes.cdll.LoadLibrary(E.get_library_path())
    _lib.espeak_Initialize.restype = ctypes.c_int
    _sr = _lib.espeak_Initialize(2, 0, os.path.dirname(data).encode(), 0)  # AUDIO_OUTPUT_SYNCHRONOUS
    if _sr <= 0:
        _sr = _lib.espeak_Initialize(2, 0, data.encode(), 0)
    _lib.espeak_SetVoiceByName(voice.encode())
    _lib.espeak_SetParameter(1, rate, 0)   # rate (words/min)
    _lib.espeak_SetParameter(3, pitch, 0)  # pitch 0-100

_buf = []
_CB = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.POINTER(ctypes.c_short), ctypes.c_int, ctypes.c_void_p)
@_CB
def _cb(wav, n, ev):
    if wav and n > 0: _buf.append(np.ctypeslib.as_array(wav, shape=(n,)).copy())
    return 0

def say(text, voice="en-us", rate=150, pitch=45):
    """Returns (float32 samples, sample_rate)."""
    _init(voice, rate, pitch)
    _lib.espeak_SetSynthCallback(_cb)
    _buf.clear()
    b = text.encode("utf-8") + b"\0"
    _lib.espeak_Synth(ctypes.c_char_p(b), ctypes.c_size_t(len(b)), 0, 0, 0, 1, None, None)  # espeakCHARS_UTF8
    _lib.espeak_Synchronize()
    a = np.concatenate(_buf).astype(np.float32) / 32768 if _buf else np.zeros(1, np.float32)
    return a, _sr
