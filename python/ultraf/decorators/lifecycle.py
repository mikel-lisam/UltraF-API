def startup(function):
    function.__ultraf_startup__ = True
    return function

def shutdown(function):
    function.__ultraf_shutdown__ = True
    return function
