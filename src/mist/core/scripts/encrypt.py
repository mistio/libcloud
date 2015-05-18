from passlib.context import CryptContext

pwd_context = CryptContext(
    schemes=["pbkdf2_sha512", "hex_sha256"],
    default="pbkdf2_sha512",
    deprecated=["hex_sha256"],
    pbkdf2_sha512__min_rounds=20000
)


def get_encrypted_value(value):
    hashed_pwd = pwd_context.encrypt(value)
    return hashed_pwd


if __name__ == "__main__":
    while True:
        resp = raw_input("Give value to be encrypted(or exit to finish)? ")
        if resp == 'exit' or resp == 'Exit' or resp == 'EXIT':
            break
        print(str(get_encrypted_value(resp)))
