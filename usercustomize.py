"""Custom initialization for local environment (executed after sitecustomize)."""

def _patch_multimethod():
    try:
        import multimethod
    except Exception:
        return

    if not hasattr(multimethod, "overload"):
        multimethod.overload = multimethod.multimethod

    signature_cls = getattr(multimethod, "signature", None)
    if signature_cls is None:
        return

    def _safe_signature_le(self, other):
        if self.required > len(other):
            return False
        for candidate, expected in zip(other, self):
            try:
                if not issubclass(candidate, expected):
                    return False
            except TypeError:
                return False
        return True

    def _safe_signature_lt(self, other):
        return self != other and self <= other

    signature_cls.__le__ = _safe_signature_le
    signature_cls.__lt__ = _safe_signature_lt


_patch_multimethod()
