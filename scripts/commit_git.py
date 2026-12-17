from dulwich.repo import Repo
from dulwich import porcelain
repo=Repo('.')
porcelain.add(repo, paths=['.'])
s=porcelain.status(repo)
print('staged', s.staged)
msg='docs: finalize dataset, report, evaluation, and hosting notes'
porcelain.commit(repo, message=msg.encode('utf-8'), author=b'Course Project <course@example.com>', committer=b'Course Project <course@example.com>')
print('head', repo.head().decode())
