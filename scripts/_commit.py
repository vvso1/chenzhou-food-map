from dulwich.repo import Repo
from dulwich import porcelain
repo=Repo('.')
porcelain.add(repo, paths=['.'])
print('staged', porcelain.status(repo).staged)
porcelain.commit(repo, message=b'chore: remove local QA artifacts', author=b'Course Project <course@example.com>', committer=b'Course Project <course@example.com>')
print('head', repo.head().decode())
