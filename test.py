import asyncio


async def my_stream_generator() :
    for index in range(100):
        await asyncio.sleep(1)
        yield f"{index}"

async def main():
    async for item in my_stream_generator():
        print(item)
asyncio.run(main())