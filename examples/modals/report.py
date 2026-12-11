import sekai_py
from sekai_py import app_commands

import traceback

# The guild in which this slash command will be registered.
# It is recommended to have a test guild to separate from your "production" bot
TEST_GUILD = sekai_py.Object(0)
# The ID of the channel where reports will be sent to
REPORTS_CHANNEL_ID = 0


class MyClient(sekai_py.Client):
    # Suppress error on the User attribute being None since it fills up later
    user: sekai_py.ClientUser

    def __init__(self) -> None:
        # Just default intents and a `sekai_py.Client` instance
        # We don't need a `commands.Bot` instance because we are not
        # creating text-based commands.
        intents = sekai_py.Intents.default()
        super().__init__(intents=intents)

        # We need an `sekai_py.app_commands.CommandTree` instance
        # to register application commands (slash commands in this case)
        self.tree = app_commands.CommandTree(self)

    async def on_ready(self):
        print(f'Logged in as {self.user} (ID: {self.user.id})')
        print('------')

    async def setup_hook(self) -> None:
        await self.tree.sync(guild=TEST_GUILD)


# Define a modal dialog for reporting issues or feedback
class ReportModal(sekai_py.ui.Modal, title='Your Report'):
    topic = sekai_py.ui.Label(
        text='Topic',
        description='Select the topic of the report.',
        component=sekai_py.ui.Select(
            placeholder='Choose a topic...',
            options=[
                sekai_py.SelectOption(label='Bug', description='Report a bug in the bot'),
                sekai_py.SelectOption(label='Feedback', description='Provide feedback or suggestions'),
                sekai_py.SelectOption(label='Feature Request', description='Request a new feature'),
                sekai_py.SelectOption(label='Performance', description='Report performance issues'),
                sekai_py.SelectOption(label='UI/UX', description='Report user interface or experience issues'),
                sekai_py.SelectOption(label='Security', description='Report security vulnerabilities'),
                sekai_py.SelectOption(label='Other', description='Other types of reports'),
            ],
        ),
    )
    report_title = sekai_py.ui.Label(
        text='Title',
        description='A short title for the report.',
        component=sekai_py.ui.TextInput(
            style=sekai_py.TextStyle.short,
            placeholder='The bot does not respond to commands',
            max_length=120,
        ),
    )
    description = sekai_py.ui.Label(
        text='Description',
        description='A detailed description of the report.',
        component=sekai_py.ui.TextInput(
            style=sekai_py.TextStyle.paragraph,
            placeholder='When I use /ping, the bot does not respond at all. There are no error messages.',
            max_length=2000,
        ),
    )
    images = sekai_py.ui.Label(
        text='Images',
        description='Upload any relevant images for your report (optional).',
        component=sekai_py.ui.FileUpload(
            max_values=10,
            custom_id='report_images',
            required=False,
        ),
    )
    footer = sekai_py.ui.TextDisplay(
        'Please ensure your report follows the server rules. Any kind of abuse will result in a ban.'
    )

    def to_view(self, interaction: sekai_py.Interaction) -> sekai_py.ui.LayoutView:
        # Tell the type checker what our components are...
        assert isinstance(self.topic.component, sekai_py.ui.Select)
        assert isinstance(self.description.component, sekai_py.ui.TextInput)
        assert isinstance(self.report_title.component, sekai_py.ui.TextInput)
        assert isinstance(self.images.component, sekai_py.ui.FileUpload)

        topic = self.topic.component.values[0]
        title = self.report_title.component.value
        description = self.description.component.value
        files = self.images.component.values

        view = sekai_py.ui.LayoutView()
        container = sekai_py.ui.Container()
        view.add_item(container)

        container.add_item(sekai_py.ui.TextDisplay(f'-# User Report\n## {topic}'))

        timestamp = sekai_py.utils.format_dt(interaction.created_at, 'F')
        footer = sekai_py.ui.TextDisplay(f'-# Reported by {interaction.user} (ID: {interaction.user.id}) | {timestamp}')

        container.add_item(sekai_py.ui.TextDisplay(f'### {title}'))
        container.add_item(sekai_py.ui.TextDisplay(f'>>> {description}'))

        if files:
            gallery = sekai_py.ui.MediaGallery()
            gallery.items = [sekai_py.MediaGalleryItem(media=attachment.url) for attachment in files]
            container.add_item(gallery)

        container.add_item(footer)
        return view

    async def on_submit(self, interaction: sekai_py.Interaction[MyClient]):
        view = self.to_view(interaction)

        # Send the report to the designated channel
        reports_channel = interaction.client.get_partial_messageable(REPORTS_CHANNEL_ID)
        await reports_channel.send(view=view)
        await interaction.response.send_message('Thank you for your report! We will look into it shortly.', ephemeral=True)

    async def on_error(self, interaction: sekai_py.Interaction, error: Exception) -> None:
        await interaction.response.send_message('Oops! Something went wrong.', ephemeral=True)

        # Make sure we know what the error actually is
        traceback.print_exception(type(error), error, error.__traceback__)


client = MyClient()


@client.tree.command(guild=TEST_GUILD, description='Report an issue or provide feedback.')
async def report(interaction: sekai_py.Interaction):
    # Send the modal with an instance of our `ReportModal` class
    # Since modals require an interaction, they cannot be done as a response to a text command.
    # They can only be done as a response to either an application command or a button press.
    await interaction.response.send_modal(ReportModal())


client.run('token')
