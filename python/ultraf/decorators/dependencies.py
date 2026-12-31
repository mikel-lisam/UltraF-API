from ultraf.dependencies import Depends


def depends(dependency=None, use_cache: bool = True):
    return Depends(dependency, use_cache=use_cache)
