import bcrypt, warnings
warnings.filterwarnings('ignore')
# Test hash/verify
pwd = b'Admin@123'
salt = bcrypt.gensalt(rounds=12)
hashed = bcrypt.hashpw(pwd, salt)
ok = bcrypt.checkpw(pwd, hashed)
result = open('test_result.txt','w')
result.write(f'bcrypt version: {bcrypt.__version__}\n')
result.write(f'hash: {hashed.decode()}\n')
result.write(f'verify: {ok}\n')
result.close()
