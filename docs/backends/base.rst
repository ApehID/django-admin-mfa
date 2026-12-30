API Reference
-------------

``BaseBackend``

.. py:class:: BaseBackend

    Base class for implementing MFA provider integrations.

    .. py:method::  is_enabled(user, opt=None)

        Check whether the user has MFA enabled.

        :param user: Django user instance.
        :returns: bool.
