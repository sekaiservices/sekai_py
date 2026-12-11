# This example requires the 'members' privileged intent to function.

import sekai_py


class MyClient(sekai_py.Client):
    # Suppress error on the User attribute being None since it fills up later
    user: sekai_py.ClientUser

    async def on_ready(self):
        print(f'Logged in as {self.user} (ID: {self.user.id})')
        print('------')

    async def on_member_join(self, member):
        guild = member.guild
        if guild.system_channel is not None:
            to_send = f'Welcome {member.mention} to {guild.name}!'
            await guild.system_channel.send(to_send)


intents = sekai_py.Intents.default()
intents.members = True

client = MyClient(intents=intents)
client.run('token')
