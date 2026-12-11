.. currentmodule:: sekai_py

API Reference
===============

The following section outlines the API of discord.py's command extension module.

.. _ext_commands_api_bot:

Bots
------

Bot
~~~~

.. attributetable:: sekai_py.ext.commands.Bot

.. autoclass:: sekai_py.ext.commands.Bot
    :members:
    :inherited-members:
    :exclude-members: after_invoke, before_invoke, check, check_once, command, event, group, hybrid_command, hybrid_group, listen

    .. automethod:: Bot.after_invoke()
        :decorator:

    .. automethod:: Bot.before_invoke()
        :decorator:

    .. automethod:: Bot.check()
        :decorator:

    .. automethod:: Bot.check_once()
        :decorator:

    .. automethod:: Bot.command(*args, **kwargs)
        :decorator:

    .. automethod:: Bot.event()
        :decorator:

    .. automethod:: Bot.group(*args, **kwargs)
        :decorator:

    .. automethod:: Bot.hybrid_command(name=..., with_app_command=True, *args, **kwargs)
        :decorator:

    .. automethod:: Bot.hybrid_group(name=..., with_app_command=True, *args, **kwargs)
        :decorator:

    .. automethod:: Bot.listen(name=None)
        :decorator:

AutoShardedBot
~~~~~~~~~~~~~~~~

.. attributetable:: sekai_py.ext.commands.AutoShardedBot

.. autoclass:: sekai_py.ext.commands.AutoShardedBot
    :members:

Prefix Helpers
----------------

.. autofunction:: sekai_py.ext.commands.when_mentioned

.. autofunction:: sekai_py.ext.commands.when_mentioned_or

.. _ext_commands_api_events:

Event Reference
-----------------

These events function similar to :ref:`the regular events <sekai_py-api-events>`, except they
are custom to the command extension module.

.. function:: sekai_py.ext.commands.on_command_error(ctx, error)

    An error handler that is called when an error is raised
    inside a command either through user input error, check
    failure, or an error in your own code.

    A default one is provided (:meth:`.Bot.on_command_error`).

    :param ctx: The invocation context.
    :type ctx: :class:`.Context`
    :param error: The error that was raised.
    :type error: :class:`.CommandError` derived

.. function:: sekai_py.ext.commands.on_command(ctx)

    An event that is called when a command is found and is about to be invoked.

    This event is called regardless of whether the command itself succeeds via
    error or completes.

    :param ctx: The invocation context.
    :type ctx: :class:`.Context`

.. function:: sekai_py.ext.commands.on_command_completion(ctx)

    An event that is called when a command has completed its invocation.

    This event is called only if the command succeeded, i.e. all checks have
    passed and the user input it correctly.

    :param ctx: The invocation context.
    :type ctx: :class:`.Context`

.. _ext_commands_api_command:

Commands
----------

Decorators
~~~~~~~~~~~~

.. autofunction:: sekai_py.ext.commands.command
    :decorator:

.. autofunction:: sekai_py.ext.commands.group
    :decorator:

.. autofunction:: sekai_py.ext.commands.hybrid_command
    :decorator:

.. autofunction:: sekai_py.ext.commands.hybrid_group
    :decorator:


Command
~~~~~~~~~

.. attributetable:: sekai_py.ext.commands.Command

.. autoclass:: sekai_py.ext.commands.Command
    :members:
    :special-members: __call__
    :exclude-members: after_invoke, before_invoke, error

    .. automethod:: Command.after_invoke()
        :decorator:

    .. automethod:: Command.before_invoke()
        :decorator:

    .. automethod:: Command.error()
        :decorator:

Group
~~~~~~

.. attributetable:: sekai_py.ext.commands.Group

.. autoclass:: sekai_py.ext.commands.Group
    :members:
    :inherited-members:
    :exclude-members: after_invoke, before_invoke, command, error, group

    .. automethod:: Group.after_invoke()
        :decorator:

    .. automethod:: Group.before_invoke()
        :decorator:

    .. automethod:: Group.command(*args, **kwargs)
        :decorator:

    .. automethod:: Group.error()
        :decorator:

    .. automethod:: Group.group(*args, **kwargs)
        :decorator:

GroupMixin
~~~~~~~~~~~

.. attributetable:: sekai_py.ext.commands.GroupMixin

.. autoclass:: sekai_py.ext.commands.GroupMixin
    :members:
    :exclude-members: command, group

    .. automethod:: GroupMixin.command(*args, **kwargs)
        :decorator:

    .. automethod:: GroupMixin.group(*args, **kwargs)
        :decorator:

HybridCommand
~~~~~~~~~~~~~~

.. attributetable:: sekai_py.ext.commands.HybridCommand

.. autoclass:: sekai_py.ext.commands.HybridCommand
    :members:
    :special-members: __call__
    :exclude-members: after_invoke, autocomplete, before_invoke, error

    .. automethod:: HybridCommand.after_invoke()
        :decorator:

    .. automethod:: HybridCommand.autocomplete(name)
        :decorator:

    .. automethod:: HybridCommand.before_invoke()
        :decorator:

    .. automethod:: HybridCommand.error()
        :decorator:

HybridGroup
~~~~~~~~~~~~

.. attributetable:: sekai_py.ext.commands.HybridGroup

.. autoclass:: sekai_py.ext.commands.HybridGroup
    :members:
    :inherited-members:
    :exclude-members: after_invoke, autocomplete, before_invoke, command, error, group

    .. automethod:: HybridGroup.after_invoke()
        :decorator:

    .. automethod:: HybridGroup.autocomplete(name)
        :decorator:

    .. automethod:: HybridGroup.before_invoke()
        :decorator:

    .. automethod:: HybridGroup.command(*args, **kwargs)
        :decorator:

    .. automethod:: HybridGroup.error()
        :decorator:

    .. automethod:: HybridGroup.group(*args, **kwargs)
        :decorator:


.. _ext_commands_api_cogs:

Cogs
------

Cog
~~~~

.. attributetable:: sekai_py.ext.commands.Cog

.. autoclass:: sekai_py.ext.commands.Cog
    :members:

GroupCog
~~~~~~~~~

.. attributetable:: sekai_py.ext.commands.GroupCog

.. autoclass:: sekai_py.ext.commands.GroupCog
    :members: interaction_check


CogMeta
~~~~~~~~

.. attributetable:: sekai_py.ext.commands.CogMeta

.. autoclass:: sekai_py.ext.commands.CogMeta
    :members:

.. _ext_commands_help_command:

Help Commands
---------------

HelpCommand
~~~~~~~~~~~~

.. attributetable:: sekai_py.ext.commands.HelpCommand

.. autoclass:: sekai_py.ext.commands.HelpCommand
    :members:

DefaultHelpCommand
~~~~~~~~~~~~~~~~~~~

.. attributetable:: sekai_py.ext.commands.DefaultHelpCommand

.. autoclass:: sekai_py.ext.commands.DefaultHelpCommand
    :members:
    :exclude-members: send_bot_help, send_cog_help, send_group_help, send_command_help, prepare_help_command

MinimalHelpCommand
~~~~~~~~~~~~~~~~~~~

.. attributetable:: sekai_py.ext.commands.MinimalHelpCommand

.. autoclass:: sekai_py.ext.commands.MinimalHelpCommand
    :members:
    :exclude-members: send_bot_help, send_cog_help, send_group_help, send_command_help, prepare_help_command

Paginator
~~~~~~~~~~

.. attributetable:: sekai_py.ext.commands.Paginator

.. autoclass:: sekai_py.ext.commands.Paginator
    :members:

Enums
------

.. class:: BucketType
    :module: sekai_py.ext.commands

    Specifies a type of bucket for, e.g. a cooldown.

    .. attribute:: default

        The default bucket operates on a global basis.
    .. attribute:: user

        The user bucket operates on a per-user basis.
    .. attribute:: guild

        The guild bucket operates on a per-guild basis.
    .. attribute:: channel

        The channel bucket operates on a per-channel basis.
    .. attribute:: member

        The member bucket operates on a per-member basis.
    .. attribute:: category

        The category bucket operates on a per-category basis.
    .. attribute:: role

        The role bucket operates on a per-role basis.

        .. versionadded:: 1.3


.. _ext_commands_api_checks:

Checks
-------

.. autofunction:: sekai_py.ext.commands.check(predicate)
    :decorator:

.. autofunction:: sekai_py.ext.commands.check_any(*checks)
    :decorator:

.. autofunction:: sekai_py.ext.commands.has_role(item)
    :decorator:

.. autofunction:: sekai_py.ext.commands.has_permissions(**perms)
    :decorator:

.. autofunction:: sekai_py.ext.commands.has_guild_permissions(**perms)
    :decorator:

.. autofunction:: sekai_py.ext.commands.has_any_role(*items)
    :decorator:

.. autofunction:: sekai_py.ext.commands.bot_has_role(item)
    :decorator:

.. autofunction:: sekai_py.ext.commands.bot_has_permissions(**perms)
    :decorator:

.. autofunction:: sekai_py.ext.commands.bot_has_guild_permissions(**perms)
    :decorator:

.. autofunction:: sekai_py.ext.commands.bot_has_any_role(*items)
    :decorator:

.. autofunction:: sekai_py.ext.commands.cooldown(rate, per, type=sekai_py.ext.commands.BucketType.default)
    :decorator:

.. autofunction:: sekai_py.ext.commands.dynamic_cooldown(cooldown, type)
    :decorator:

.. autofunction:: sekai_py.ext.commands.max_concurrency(number, per=sekai_py.ext.commands.BucketType.default, *, wait=False)
    :decorator:

.. autofunction:: sekai_py.ext.commands.before_invoke(coro)
    :decorator:

.. autofunction:: sekai_py.ext.commands.after_invoke(coro)
    :decorator:

.. autofunction:: sekai_py.ext.commands.guild_only(,)
    :decorator:

.. autofunction:: sekai_py.ext.commands.dm_only(,)
    :decorator:

.. autofunction:: sekai_py.ext.commands.is_owner(,)
    :decorator:

.. autofunction:: sekai_py.ext.commands.is_nsfw(,)
    :decorator:

.. _ext_commands_api_context:

Context
--------

.. attributetable:: sekai_py.ext.commands.Context

.. autoclass:: sekai_py.ext.commands.Context
    :members:
    :inherited-members:
    :exclude-members: typing

    .. automethod:: sekai_py.ext.commands.Context.typing
        :async-with:

.. _ext_commands_api_converters:

Converters
------------

.. attributetable:: sekai_py.ext.commands.Converter

.. autoclass:: sekai_py.ext.commands.Converter
    :members:

.. attributetable:: sekai_py.ext.commands.ObjectConverter

.. autoclass:: sekai_py.ext.commands.ObjectConverter
    :members:

.. attributetable:: sekai_py.ext.commands.MemberConverter

.. autoclass:: sekai_py.ext.commands.MemberConverter
    :members:

.. attributetable:: sekai_py.ext.commands.UserConverter

.. autoclass:: sekai_py.ext.commands.UserConverter
    :members:

.. attributetable:: sekai_py.ext.commands.MessageConverter

.. autoclass:: sekai_py.ext.commands.MessageConverter
    :members:

.. attributetable:: sekai_py.ext.commands.PartialMessageConverter

.. autoclass:: sekai_py.ext.commands.PartialMessageConverter
    :members:

.. attributetable:: sekai_py.ext.commands.GuildChannelConverter

.. autoclass:: sekai_py.ext.commands.GuildChannelConverter
    :members:

.. attributetable:: sekai_py.ext.commands.TextChannelConverter

.. autoclass:: sekai_py.ext.commands.TextChannelConverter
    :members:

.. attributetable:: sekai_py.ext.commands.VoiceChannelConverter

.. autoclass:: sekai_py.ext.commands.VoiceChannelConverter
    :members:

.. attributetable:: sekai_py.ext.commands.StageChannelConverter

.. autoclass:: sekai_py.ext.commands.StageChannelConverter
    :members:

.. attributetable:: sekai_py.ext.commands.CategoryChannelConverter

.. autoclass:: sekai_py.ext.commands.CategoryChannelConverter
    :members:

.. attributetable:: sekai_py.ext.commands.ForumChannelConverter

.. autoclass:: sekai_py.ext.commands.ForumChannelConverter
    :members:

.. attributetable:: sekai_py.ext.commands.InviteConverter

.. autoclass:: sekai_py.ext.commands.InviteConverter
    :members:

.. attributetable:: sekai_py.ext.commands.GuildConverter

.. autoclass:: sekai_py.ext.commands.GuildConverter
    :members:

.. attributetable:: sekai_py.ext.commands.RoleConverter

.. autoclass:: sekai_py.ext.commands.RoleConverter
    :members:

.. attributetable:: sekai_py.ext.commands.GameConverter

.. autoclass:: sekai_py.ext.commands.GameConverter
    :members:

.. attributetable:: sekai_py.ext.commands.ColourConverter

.. autoclass:: sekai_py.ext.commands.ColourConverter
    :members:

.. attributetable:: sekai_py.ext.commands.EmojiConverter

.. autoclass:: sekai_py.ext.commands.EmojiConverter
    :members:

.. attributetable:: sekai_py.ext.commands.PartialEmojiConverter

.. autoclass:: sekai_py.ext.commands.PartialEmojiConverter
    :members:

.. attributetable:: sekai_py.ext.commands.ThreadConverter

.. autoclass:: sekai_py.ext.commands.ThreadConverter
    :members:

.. attributetable:: sekai_py.ext.commands.GuildStickerConverter

.. autoclass:: sekai_py.ext.commands.GuildStickerConverter
    :members:

.. attributetable:: sekai_py.ext.commands.ScheduledEventConverter

.. autoclass:: sekai_py.ext.commands.ScheduledEventConverter
    :members:

.. attributetable:: sekai_py.ext.commands.SoundboardSoundConverter

.. autoclass:: sekai_py.ext.commands.SoundboardSoundConverter
    :members:

.. attributetable:: sekai_py.ext.commands.Timestamp

.. autoclass:: sekai_py.ext.commands.Timestamp
    :members:

.. attributetable:: sekai_py.ext.commands.clean_content

.. autoclass:: sekai_py.ext.commands.clean_content
    :members:

.. attributetable:: sekai_py.ext.commands.Greedy

.. autoclass:: sekai_py.ext.commands.Greedy()

.. attributetable:: sekai_py.ext.commands.Range

.. autoclass:: sekai_py.ext.commands.Range()

.. autofunction:: sekai_py.ext.commands.run_converters

Flag Converter
~~~~~~~~~~~~~~~

.. attributetable:: sekai_py.ext.commands.FlagConverter

.. autoclass:: sekai_py.ext.commands.FlagConverter
    :members:

.. attributetable:: sekai_py.ext.commands.Flag

.. autoclass:: sekai_py.ext.commands.Flag()
    :members:

.. autofunction:: sekai_py.ext.commands.flag


Defaults
--------

.. attributetable:: sekai_py.ext.commands.Parameter

.. autoclass:: sekai_py.ext.commands.Parameter()
    :members:

.. autofunction:: sekai_py.ext.commands.parameter

.. autofunction:: sekai_py.ext.commands.param

.. data:: sekai_py.ext.commands.Author

    A default :class:`Parameter` which returns the :attr:`~.Context.author` for this context.

    .. versionadded:: 2.0

.. data:: sekai_py.ext.commands.CurrentChannel

    A default :class:`Parameter` which returns the :attr:`~.Context.channel` for this context.

    .. versionadded:: 2.0

.. data:: sekai_py.ext.commands.CurrentGuild

    A default :class:`Parameter` which returns the :attr:`~.Context.guild` for this context. This will never be ``None``. If the command is called in a DM context then :exc:`~sekai_py.ext.commands.NoPrivateMessage` is raised to the error handlers.

    .. versionadded:: 2.0

.. _ext_commands_api_errors:

Exceptions
-----------

.. autoexception:: sekai_py.ext.commands.CommandError
    :members:

.. autoexception:: sekai_py.ext.commands.ConversionError
    :members:

.. autoexception:: sekai_py.ext.commands.MissingRequiredArgument
    :members:

.. autoexception:: sekai_py.ext.commands.MissingRequiredAttachment
    :members:

.. autoexception:: sekai_py.ext.commands.ArgumentParsingError
    :members:

.. autoexception:: sekai_py.ext.commands.UnexpectedQuoteError
    :members:

.. autoexception:: sekai_py.ext.commands.InvalidEndOfQuotedStringError
    :members:

.. autoexception:: sekai_py.ext.commands.ExpectedClosingQuoteError
    :members:

.. autoexception:: sekai_py.ext.commands.BadArgument
    :members:

.. autoexception:: sekai_py.ext.commands.BadUnionArgument
    :members:

.. autoexception:: sekai_py.ext.commands.BadLiteralArgument
    :members:

.. autoexception:: sekai_py.ext.commands.PrivateMessageOnly
    :members:

.. autoexception:: sekai_py.ext.commands.NoPrivateMessage
    :members:

.. autoexception:: sekai_py.ext.commands.CheckFailure
    :members:

.. autoexception:: sekai_py.ext.commands.CheckAnyFailure
    :members:

.. autoexception:: sekai_py.ext.commands.CommandNotFound
    :members:

.. autoexception:: sekai_py.ext.commands.DisabledCommand
    :members:

.. autoexception:: sekai_py.ext.commands.CommandInvokeError
    :members:

.. autoexception:: sekai_py.ext.commands.TooManyArguments
    :members:

.. autoexception:: sekai_py.ext.commands.UserInputError
    :members:

.. autoexception:: sekai_py.ext.commands.CommandOnCooldown
    :members:

.. autoexception:: sekai_py.ext.commands.MaxConcurrencyReached
    :members:

.. autoexception:: sekai_py.ext.commands.NotOwner
    :members:

.. autoexception:: sekai_py.ext.commands.MessageNotFound
    :members:

.. autoexception:: sekai_py.ext.commands.MemberNotFound
    :members:

.. autoexception:: sekai_py.ext.commands.GuildNotFound
    :members:

.. autoexception:: sekai_py.ext.commands.UserNotFound
    :members:

.. autoexception:: sekai_py.ext.commands.ChannelNotFound
    :members:

.. autoexception:: sekai_py.ext.commands.ChannelNotReadable
    :members:

.. autoexception:: sekai_py.ext.commands.ThreadNotFound
    :members:

.. autoexception:: sekai_py.ext.commands.BadColourArgument
    :members:

.. autoexception:: sekai_py.ext.commands.RoleNotFound
    :members:

.. autoexception:: sekai_py.ext.commands.BadInviteArgument
    :members:

.. autoexception:: sekai_py.ext.commands.EmojiNotFound
    :members:

.. autoexception:: sekai_py.ext.commands.PartialEmojiConversionFailure
    :members:

.. autoexception:: sekai_py.ext.commands.GuildStickerNotFound
    :members:

.. autoexception:: sekai_py.ext.commands.ScheduledEventNotFound
    :members:

.. autoexception:: sekai_py.ext.commands.SoundboardSoundNotFound
    :members:

.. autoexception:: sekai_py.ext.commands.BadBoolArgument
    :members:

.. autoexception:: sekai_py.ext.commands.RangeError
    :members:

.. autoexception:: sekai_py.ext.commands.MissingPermissions
    :members:

.. autoexception:: sekai_py.ext.commands.BotMissingPermissions
    :members:

.. autoexception:: sekai_py.ext.commands.MissingRole
    :members:

.. autoexception:: sekai_py.ext.commands.BotMissingRole
    :members:

.. autoexception:: sekai_py.ext.commands.MissingAnyRole
    :members:

.. autoexception:: sekai_py.ext.commands.BotMissingAnyRole
    :members:

.. autoexception:: sekai_py.ext.commands.NSFWChannelRequired
    :members:

.. autoexception:: sekai_py.ext.commands.FlagError
    :members:

.. autoexception:: sekai_py.ext.commands.BadFlagArgument
    :members:

.. autoexception:: sekai_py.ext.commands.MissingFlagArgument
    :members:

.. autoexception:: sekai_py.ext.commands.TooManyFlags
    :members:

.. autoexception:: sekai_py.ext.commands.MissingRequiredFlag
    :members:

.. autoexception:: sekai_py.ext.commands.ExtensionError
    :members:

.. autoexception:: sekai_py.ext.commands.ExtensionAlreadyLoaded
    :members:

.. autoexception:: sekai_py.ext.commands.ExtensionNotLoaded
    :members:

.. autoexception:: sekai_py.ext.commands.NoEntryPointError
    :members:

.. autoexception:: sekai_py.ext.commands.ExtensionFailed
    :members:

.. autoexception:: sekai_py.ext.commands.ExtensionNotFound
    :members:

.. autoexception:: sekai_py.ext.commands.CommandRegistrationError
    :members:

.. autoexception:: sekai_py.ext.commands.HybridCommandError
    :members:


Exception Hierarchy
~~~~~~~~~~~~~~~~~~~~~

.. exception_hierarchy::

    - :exc:`~.DiscordException`
        - :exc:`~.commands.CommandError`
            - :exc:`~.commands.ConversionError`
            - :exc:`~.commands.UserInputError`
                - :exc:`~.commands.MissingRequiredArgument`
                - :exc:`~.commands.MissingRequiredAttachment`
                - :exc:`~.commands.TooManyArguments`
                - :exc:`~.commands.BadArgument`
                    - :exc:`~.commands.MessageNotFound`
                    - :exc:`~.commands.MemberNotFound`
                    - :exc:`~.commands.GuildNotFound`
                    - :exc:`~.commands.UserNotFound`
                    - :exc:`~.commands.ChannelNotFound`
                    - :exc:`~.commands.ChannelNotReadable`
                    - :exc:`~.commands.BadColourArgument`
                    - :exc:`~.commands.RoleNotFound`
                    - :exc:`~.commands.BadInviteArgument`
                    - :exc:`~.commands.EmojiNotFound`
                    - :exc:`~.commands.GuildStickerNotFound`
                    - :exc:`~.commands.ScheduledEventNotFound`
                    - :exc:`~.commands.SoundboardSoundNotFound`
                    - :exc:`~.commands.PartialEmojiConversionFailure`
                    - :exc:`~.commands.BadBoolArgument`
                    - :exc:`~.commands.RangeError`
                    - :exc:`~.commands.ThreadNotFound`
                    - :exc:`~.commands.FlagError`
                        - :exc:`~.commands.BadFlagArgument`
                        - :exc:`~.commands.MissingFlagArgument`
                        - :exc:`~.commands.TooManyFlags`
                        - :exc:`~.commands.MissingRequiredFlag`
                - :exc:`~.commands.BadUnionArgument`
                - :exc:`~.commands.BadLiteralArgument`
                - :exc:`~.commands.ArgumentParsingError`
                    - :exc:`~.commands.UnexpectedQuoteError`
                    - :exc:`~.commands.InvalidEndOfQuotedStringError`
                    - :exc:`~.commands.ExpectedClosingQuoteError`
            - :exc:`~.commands.CommandNotFound`
            - :exc:`~.commands.CheckFailure`
                - :exc:`~.commands.CheckAnyFailure`
                - :exc:`~.commands.PrivateMessageOnly`
                - :exc:`~.commands.NoPrivateMessage`
                - :exc:`~.commands.NotOwner`
                - :exc:`~.commands.MissingPermissions`
                - :exc:`~.commands.BotMissingPermissions`
                - :exc:`~.commands.MissingRole`
                - :exc:`~.commands.BotMissingRole`
                - :exc:`~.commands.MissingAnyRole`
                - :exc:`~.commands.BotMissingAnyRole`
                - :exc:`~.commands.NSFWChannelRequired`
            - :exc:`~.commands.DisabledCommand`
            - :exc:`~.commands.CommandInvokeError`
            - :exc:`~.commands.CommandOnCooldown`
            - :exc:`~.commands.MaxConcurrencyReached`
            - :exc:`~.commands.HybridCommandError`
        - :exc:`~.commands.ExtensionError`
            - :exc:`~.commands.ExtensionAlreadyLoaded`
            - :exc:`~.commands.ExtensionNotLoaded`
            - :exc:`~.commands.NoEntryPointError`
            - :exc:`~.commands.ExtensionFailed`
            - :exc:`~.commands.ExtensionNotFound`
    - :exc:`~.ClientException`
        - :exc:`~.commands.CommandRegistrationError`
