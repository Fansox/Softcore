from fastapi import Header, HTTPException


def require_role(required: str):
    def _guard(x_role: str = Header(default='viewer', alias='X-Role')):
        role = x_role.lower()
        if required == 'owner' and role != 'owner':
            raise HTTPException(status_code=403, detail='Owner role required')
        return role

    return _guard
