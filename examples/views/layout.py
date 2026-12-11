# This example requires the 'message_content' privileged intent to function.

from sekai_py.ext import commands

import sekai_py


class Bot(commands.Bot):
    # Suppress error on the User attribute being None since it fills up later
    user: sekai_py.ClientUser

    def __init__(self):
        intents = sekai_py.Intents.default()
        intents.message_content = True

        super().__init__(command_prefix=commands.when_mentioned_or('$'), intents=intents)

    async def on_ready(self):
        print(f'Logged in as {self.user} (ID: {self.user.id})')
        print('------')


# Define a LayoutView, which will allow us to add v2 components to it.
class Layout(sekai_py.ui.LayoutView):
    # you can add any top-level component (ui.ActionRow, ui.Section, ui.Container, ui.File, etc.) here

    action_row = sekai_py.ui.ActionRow()

    @action_row.button(label='Click Me!')
    async def action_row_button(self, interaction: sekai_py.Interaction, button: sekai_py.ui.Button):
        await interaction.response.send_message('Hi!', ephemeral=True)

    container = sekai_py.ui.Container(
        sekai_py.ui.TextDisplay(
            'Click the above button to receive a **very special** message!',
        ),
        accent_colour=sekai_py.Colour.blurple(),
    )


bot = Bot()


@bot.command()
async def layout(ctx: commands.Context):
    """Sends a very special message!"""
    await ctx.send(view=Layout())  # sending LayoutView's does not allow for sending any content, embed(s), stickers, or poll


bot.run('token')
