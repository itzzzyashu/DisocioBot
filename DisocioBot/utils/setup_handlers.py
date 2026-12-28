# ==============================================================================
# HANDLER REGISTRY (`setup_handlers.py`)
# ==============================================================================
# Collects `@add_handler(...)` decorated functions in order and registers them all at once.
from telegram.ext import ConversationHandler

from DisocioBot.learn.error_handler import error_handler

handlers = []


# Decorator factory: saves `(HandlerClass, args, func)` when applied above a handler
def add_handler(handler_class, *args, **kwargs):
    def decorator(func):
        handlers.append((handler_class, args, kwargs, func))
        return func

    return decorator


# Instantiates each saved handler and attaches it to the Telegram `Application`
def register_handlers(application):
    for handler_class, args, kwargs, func in handlers:
        if handler_class is ConversationHandler:
            # ConversationHandler is already built with its own entry_points/states/fallbacks
            handler = handler_class(*args, **kwargs)
        elif handler_class.__name__ == "ChatMemberHandler":
            # ChatMemberHandler expects (callback, chat_member_types, ...)
            handler = handler_class(func, *args, **kwargs)
        else:
            handler = handler_class(*args, callback=func, **kwargs)

        application.add_handler(handler)
    application.add_error_handler(error_handler)
