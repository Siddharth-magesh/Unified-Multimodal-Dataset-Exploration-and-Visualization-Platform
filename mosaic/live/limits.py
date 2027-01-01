"""Apply an OS-enforced process memory ceiling before reading provider data."""

import sys

from .catalog import stopped

memory_bytes: int = 512 * 1024 * 1024


def restrict_memory() -> None:
    if sys.platform == "win32":
        windows_job()
    elif sys.platform == "linux":
        import resource

        resource.setrlimit(resource.RLIMIT_AS, (memory_bytes, memory_bytes))
    else:
        raise stopped("The preview reader needs Windows or Linux memory controls.")


def windows_job() -> None:
    import ctypes as ct
    from ctypes import wintypes

    # JOBOBJECT_EXTENDED_LIMIT_INFORMATION, including the unused accounting fields.
    class job_limits(ct.Structure):
        _fields_ = [
            ("process_time", ct.c_int64), ("job_time", ct.c_int64),
            ("flags", wintypes.DWORD), ("min_set", ct.c_size_t), ("max_set", ct.c_size_t),
            ("active", wintypes.DWORD), ("affinity", ct.c_size_t),
            ("priority", wintypes.DWORD), ("scheduling", wintypes.DWORD),
            ("io_counters", ct.c_uint64 * 6), ("process_memory", ct.c_size_t),
            ("job_memory", ct.c_size_t), ("peak_process", ct.c_size_t), ("peak_job", ct.c_size_t),
        ]

    kernel: ct.WinDLL = ct.WinDLL("kernel32", use_last_error=True)
    kernel.CreateJobObjectW.argtypes = [ct.c_void_p, wintypes.LPCWSTR]
    kernel.CreateJobObjectW.restype = wintypes.HANDLE
    kernel.SetInformationJobObject.argtypes = [
        wintypes.HANDLE, ct.c_int, ct.c_void_p, wintypes.DWORD,
    ]
    kernel.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
    limits: job_limits = job_limits()
    limits.flags = 0x100  # JOB_OBJECT_LIMIT_PROCESS_MEMORY
    limits.process_memory = memory_bytes
    # The OS closes this handle when the single-use worker exits.
    job: int = kernel.CreateJobObjectW(None, None)
    if not job or not kernel.SetInformationJobObject(job, 9, ct.byref(limits), ct.sizeof(limits)):
        raise stopped("Cannot set the preview reader's memory ceiling.")
    if not kernel.AssignProcessToJobObject(job, wintypes.HANDLE(-1)):
        raise stopped("Cannot isolate the preview reader within its memory ceiling.")
