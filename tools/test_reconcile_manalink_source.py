import unittest

from reconcile_manalink_source import build_inventory, functions, normalized


class SourceInventoryTests(unittest.TestCase):
    def test_comments_literals_and_macro_braces_do_not_invent_functions(self):
        source = '''#define OPEN(x) do { \\
          fake(x); } while (0)
        /* int imaginary(int x) { return 3; } */
        struct Data { int count; };
        static int actual(int value) {
            const char* message = "} imaginary(int x) {";
            if (value) { return value; }
            return 0;
        }
        int (*callback)(int) = actual;
        int next(void) { return actual(2); }
        '''
        found, issues = functions(source)
        self.assertEqual(['actual', 'next'], [f.name for f in found])
        self.assertEqual([], issues)
        for fn in found:
            self.assertEqual(source[fn.start:fn.end], fn.text)

    def test_conditional_variants_are_diagnosed(self):
        found, issues = functions('#if X\nint a(void) {return 1;}\n#else\nint a(void) {return 2;}\n#endif\n')
        self.assertEqual(['a', 'a'], [f.name for f in found])
        self.assertEqual('multiple definitions / preprocessor variants', issues[0]['reason'])

    def test_top_level_alternative_keeps_its_own_function_header(self):
        source = """#if ENABLED
int card_a(void) {return 0;}
#else
static int legacy(void) {return 1;}
int card_a(void) {return legacy();}
#endif
"""
        found, issues = functions(source)
        self.assertEqual(['card_a', 'legacy', 'card_a'], [f.name for f in found])
        self.assertEqual(1, len(issues))
        self.assertEqual('card_a', issues[0]['name'])
        self.assertTrue(all(a.end <= b.start for a, b in zip(found, found[1:])))
        self.assertTrue(found[1].text.startswith('static int legacy'))

    def test_preprocessor_brace_damage_is_not_silently_accepted(self):
        _, issues = functions('int a(void) {\n#ifndef BROKENif(x){\nreturn 1;\n}\nreturn 2;\n}\n')
        self.assertTrue(issues)

    def test_alternative_branches_do_not_swallow_later_functions(self):
        found, issues = functions('''int a(void) {
        #ifdef STATIC
          if (one) {
        #else
          if (two) {
        #endif
            return 1;
          }
          return 0;
        }
        int b(void) {return 2;}
        ''')
        self.assertEqual(['a', 'b'], [f.name for f in found])
        self.assertEqual([], issues)

    def test_token_comparison_keeps_literal_and_operator_changes(self):
        self.assertEqual(normalized('a /* comment */ + b;'), normalized('a+b;'))
        self.assertNotEqual(normalized('a + +b;'), normalized('a++b;'))
        self.assertNotEqual(normalized('say("//one");'), normalized('say("//two");'))

    def test_odyssey_move_keeps_post_import_fix_visible(self):
        recovered = {'cards/odissey.c': 'int card_egg(void) {return 1;}'}
        imported = {'src/manalinkeh/cards/odissey.c': 'int card_egg(void) {return 1;}'}
        current = {'src/manalinkeh/cards/odissey.c': 'int card_egg(void) {return 2;}'}
        original = {'cards/odyssey.c': 'int card_egg(void) {return 3;}'}
        report = build_inventory(recovered, imported, current, original,
                                 ['cards/odissey.c', 'cards/odyssey.c'], list(current))
        item, = report['local_function_changes']
        self.assertEqual('move-local-fix-to-odyssey', item['disposition'])
        self.assertEqual('cards/odyssey.c', item['original']['path'])
        self.assertTrue(report['files'][0]['upstream_deleted'])

    def test_unchanged_original_body_and_new_local_helper_are_distinct(self):
        recovered = {'cards/a.c': 'int card_a(void) {return 1;}'}
        imported = {'src/manalinkeh/cards/a.c': recovered['cards/a.c']}
        current = {'src/manalinkeh/cards/a.c': 'int card_a(void) {return 2;}\nstatic int helper(void) {return 0;}'}
        report = build_inventory(recovered, imported, current, recovered,
                                 [], list(current))
        dispositions = {x['name']: x['disposition'] for x in report['local_function_changes']}
        self.assertEqual('upstream-body-unchanged-carry-local-fix', dispositions['card_a'])
        self.assertEqual('local-helper-or-missing-upstream-review', dispositions['helper'])

    def test_original_port_adaptation_survives_even_without_later_edits(self):
        recovered = {'cards/a.c': 'int card_a(void) {return raw_pointer();}'}
        imported = {'src/manalinkeh/cards/a.c': 'int card_a(void) {return typed_host_adapter();}'}
        original = {'cards/a.c': 'int card_a(void) {return original_api();}'}
        report = build_inventory(recovered, imported, imported, original,
                                 ['cards/a.c'], [])
        self.assertEqual([], report['local_function_changes'])
        item, = report['original_port_function_changes']
        self.assertEqual('card_a', item['name'])
        self.assertEqual('review-original-port-adaptation', item['disposition'])


if __name__ == '__main__':
    unittest.main()
