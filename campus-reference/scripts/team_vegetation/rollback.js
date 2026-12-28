// Browser console rollback. Preserve route, clock, season and other groups' flags.
const url=new URL(location.href)
url.searchParams.delete('grass')
url.searchParams.set('vegetation','off')
location.replace(url.href)
