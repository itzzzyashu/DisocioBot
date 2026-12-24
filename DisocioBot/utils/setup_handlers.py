# ==============================================================================
# HANDLER REGISTRY (`handlersdry.py`)
# ==============================================================================
# Collects `@add_handler(...)` decorated functions in order and registers them all at once.

handlers = []


# Decorator factory: saves `(HandlerClass, args, func)` when applied above a handler
def add_handler(handler_class, *args):
    def decorator(func):
        handlers.append((handler_class, args, func))
        return func

    return decorator


# Instantiates each saved handler and attaches it to the Telegram `Application`
def register_handlers(application):
    for handler_class, args, func in handlers:
        application.add_handler(handler_class(*args, func))
