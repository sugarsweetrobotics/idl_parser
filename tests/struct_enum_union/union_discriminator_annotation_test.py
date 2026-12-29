"""Tests for issue #161: annotations on a union discriminator.

IDL 4.2 and DDS-XTypes 1.3 allow annotations on the discriminator type,
e.g. "union U switch (@key long)". This used to be a syntax error, because
the annotation was read as part of the type name. The annotations are now
kept in IDLUnion.discriminator_annotations.
"""
import unittest

from idl_parser import parser
from idl_parser.exception import InvalidIDLSyntaxError


def union(idl, name='U'):
    root = parser.IDLParser().load(idl)
    return root.union_by_name(name)


class DiscriminatorAnnotationTest(unittest.TestCase):
    def test_key_on_discriminator(self):
        u = union('union U switch (@key long) { case 1: long a; };')
        self.assertEqual(u.descriminator_kind, 'long')
        self.assertEqual(u.discriminator_type.name, 'long')
        self.assertEqual([a.name for a in u.discriminator_annotations], ['key'])
        self.assertEqual([m.name for m in u.members], ['a'])

    def test_annotations_with_arguments_and_several_words(self):
        u = union('union U switch (@key @id(3) unsigned long long) { case 1: long a; };')
        self.assertEqual(u.descriminator_kind, 'unsigned long long')
        anns = u.discriminator_annotations
        self.assertEqual([a.name for a in anns], ['key', 'id'])
        self.assertEqual(anns[1].args, ['3'])

    def test_named_parameters(self):
        u = union('union U switch (@range(min=0, max=3) short) { case 1: long a; };')
        self.assertEqual(u.discriminator_annotations[0].params, {'min': '0', 'max': '3'})

    def test_annotation_on_enum_discriminator(self):
        root = parser.IDLParser().load(
            'enum E { A, B }; union U switch (@key E) { case A: long a; };')
        u = root.union_by_name('U')
        self.assertTrue(u.discriminator_type.is_enum)
        self.assertEqual([a.name for a in u.discriminator_annotations], ['key'])

    def test_no_annotation(self):
        u = union('union U switch (long) { case 1: long a; };')
        self.assertEqual(u.discriminator_annotations, [])

    def test_annotation_without_type(self):
        with self.assertRaises(InvalidIDLSyntaxError):
            union('union U switch (@key) { case 1: long a; };')


if __name__ == '__main__':
    unittest.main()
