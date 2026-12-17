from dulwich.repo import Repo
from dulwich import porcelain
import os
repo = Repo.init('.')
repo.refs.set_symbolic_ref(b'HEAD', b'refs/heads/main')
porcelain.add(repo, paths=['.'])
status = porcelain.status(repo)
print('staged', len(status.staged))
msg = 'feat: Chenzhou food map with open-source embeddings and hallucination audit'
porcelain.commit(repo, message=msg.encode('utf-8'), author=b'Course Project <course@example.com>', committer=b'Course Project <course@example.com>')
print('commit', repo.head().decode())
