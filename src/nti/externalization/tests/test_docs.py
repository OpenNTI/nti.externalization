# -*- coding: utf-8 -*-
"""
Tests for the sphinx documentation using `Manuel
<https://pythonhosted.org/manuel/>`_.
"""

import doctest
import os.path
import re
import unittest

from zope.testing import cleanup
from zope.testing import renormalizing

import manuel.capture
import manuel.codeblock
import manuel.doctest
import manuel.ignore
import manuel.testing

checker = renormalizing.RENormalizing([
    # Python 3 bytes add a "b".
    (re.compile("b('.*?')"), r"\1"),
    # and remove the 'u'
    (re.compile("u('.*?')"), r"\1"),
])

# Sphinx-ext-doctest dosen't run ..code-block:: expressions,
# it needs ..testcode. Make manuel recognize that too
# Obviously the better way to do this would be to write
# our own; it's a pretty simple module.. But this is faster.

CODEBLOCK_START = re.compile(
    r'(^\.\.\s*(invisible-)?code(-block)?::?\s*python\b(?:\s*\:[\w-]+\:.*\n)*)'
    r'|(^\.\.\s*testcode::)',
    re.MULTILINE)
manuel.codeblock.CODEBLOCK_START = CODEBLOCK_START

def test_suite():
    try:
        import meteorjson
    except ModuleNotFoundError:
        meteorjson = None # type:ignore

    here = os.path.dirname(__file__)
    while not os.path.exists(os.path.join(here, 'setup.py')):
        here = os.path.join(here, '..')

    here = os.path.abspath(here)
    docs = os.path.join(here, 'docs')

    files_to_test = (
        'basics.rst',
        'externalization.rst',
        'internalization.rst',
    ) if meteorjson else ()

    paths = [os.path.join(docs, f) for f in files_to_test]
    kwargs = {'tearDown': lambda _: cleanup.cleanUp()}
    m = manuel.ignore.Manuel()
    m += manuel.doctest.Manuel(checker=checker, optionflags=(
        doctest.NORMALIZE_WHITESPACE
        | doctest.ELLIPSIS
        | doctest.IGNORE_EXCEPTION_DETAIL
    ))
    m += manuel.codeblock.Manuel()
    m += manuel.capture.Manuel()

    suite = unittest.TestSuite()
    suite.addTest(
        manuel.testing.TestSuite(
            m,
            *paths,
            **kwargs
        )
    )

    return suite

if __name__ == '__main__':
    unittest.main()
