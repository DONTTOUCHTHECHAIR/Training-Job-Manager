import modal

stub = modal.App("start")

@stub.function()
def start():
    return "Hello, Modal!"