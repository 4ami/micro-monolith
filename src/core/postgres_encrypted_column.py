from sqlalchemy.types import TypeDecorator, LargeBinary, String
from sqlalchemy.sql import func, cast

class EncryptedStringColumn(TypeDecorator):
    """
    Automatically encrypts strings using PostgreSQL pgcrypto on the way in
    and decrypts them on the way out.
    """
    impl=LargeBinary

    def __init__(self, key:str, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.key = key

    def bind_expression(self, bindparam):
        return func.pgp_sym_encrypt(cast(bindparam, String), self.key)
    
    def column_expression(self, column):
        return func.pgp_sym_decrypt(column, self.key)