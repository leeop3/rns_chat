import RNS, LXMF, os, base64
class RNSBackend:
    def __init__(self, storage_path, callback_obj):
        self.storage_path = storage_path
        self.callback = callback_obj
    def start_rns(self, nickname):
        if not os.path.exists(self.storage_path): os.makedirs(self.storage_path)
        self.rns = RNS.Reticulum(configpath=self.storage_path)
        self.ident = RNS.Identity()
        self.lxm = LXMF.LXMRouter(storagepath=self.storage_path, identity=self.ident)
        self.lxm.register_delivery_callback(self.on_rx)
        self.ident.announce()
    def on_rx(self, lxm):
        content = lxm.content.decode()
        sender = RNS.hexrep(lxm.source_hash)
        is_img = content.startswith("IMG:")
        data = content[4:] if is_img else content
        if is_img:
            path = os.path.join(self.storage_path, "rx.png")
            with open(path, "wb") as f: f.write(base64.b64decode(data))
            data = path
        self.callback.on_message_received(sender, data, is_img)
    def send_text(self, dest_hex, text):
        dest_hash = RNS.full_hash(bytes.fromhex(dest_hex))
        recipient = RNS.Identity.recall(dest_hash)
        if recipient:
            self.lxm.handle_outbound(LXMF.LXMessage(recipient, self.ident, text.encode()))
