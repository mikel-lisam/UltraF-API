"""Optional profiling hooks."""
import cProfile
import io
import pstats


def profile(callable_, *args, **kwargs):
    profiler = cProfile.Profile()
    profiler.enable()
    try:
        return callable_(*args, **kwargs)
    finally:
        profiler.disable()
        output = io.StringIO()
        pstats.Stats(profiler, stream=output).sort_stats("cumulative").print_stats(20)
        callable_.__profile__ = output.getvalue()
