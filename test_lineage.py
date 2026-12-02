import unittest
from lineage import trace_visibility as trace
from monitor import CASES,CLOSED,OPEN,HEAD


class LineageTests(unittest.TestCase):
    def check(self, rows, writer, head, reader, expected):
        result=trace(rows,writer=writer,head=head,reader=reader)
        self.assertIs(type(result),tuple)
        self.assertEqual(result,expected)
        for status in result:
            self.assertIs(type(status),str)

    def test_retained_control(self):
        _,rows,w,r,expected=CASES[0]
        self.check(rows,w,HEAD,r,expected)

    def test_side_branch_is_not_older_or_included(self):
        _,rows,w,r,expected=CASES[1]
        self.check(rows,w,HEAD,r,expected)

    def test_missing_parent_row_is_still_proven(self):
        _,rows,w,r,expected=CASES[2]
        self.check(rows,w,HEAD,r,expected)
        self.check(rows,"faded-90",HEAD,"faded-90",("included","older"))

    def test_head_equality_is_proof_even_without_row(self):
        self.check((), "head","head","head", ("included","at_head"))
        self.check((), "head","head","other", ("included","unknown"))

    def test_missing_head_and_missing_targets(self):
        self.check(CLOSED,"snap-90",None,"snap-999",("unknown","unknown"))
        self.check(CLOSED,None,HEAD,None,("unknown","unknown"))
        self.check(CLOSED,None,HEAD,HEAD,("unknown","at_head"))

    def test_existing_but_missing_head_row_does_not_use_unrelated_rows(self):
        self.check(CLOSED,"snap-90","unretained","snap-999",("unknown","unknown"))

    def test_explicit_root_not_same_as_unknown(self):
        self.check((("h",None),),"lost","h","lost",("not_in_lineage","not_in_lineage"))
        self.check((),"lost","h","lost",("unknown","unknown"))

    def test_found_member_and_unknown_beyond_gap(self):
        rows=(("h","a"),("a","b"),("unused","old"),("old",None))
        self.check(rows,"old","h","a",("unknown","older"))
        self.check(rows,"a","h","old",("included","unknown"))

    def test_no_reverse_edges_following(self):
        rows=(("head","root"),("desc","head"),("root",None))
        self.check(rows,"desc","head","desc",("not_in_lineage","not_in_lineage"))
        self.check(rows,"desc","desc","head",("included","older"))

    def test_literal_ids_and_order(self):
        rows=(("Ω","é"),("é","e\u0301"),("e\u0301",None),(" É ",None))
        self.check(rows,"é","Ω","e\u0301",("included","older"))
        self.check(rows[::-1],"é","Ω","e\u0301",("included","older"))
        self.check(rows,"É","Ω"," É ",("not_in_lineage","not_in_lineage"))

    def test_large_chain_iterative(self):
        n=10000
        rows=tuple((str(i),None if i == 0 else str(i-1)) for i in range(n))
        self.check(rows,"0",str(n-1),"1",("included","older"))
        self.check(rows,"other",str(n-1),"other",("not_in_lineage","not_in_lineage"))

    def test_repeated_calls_no_state(self):
        self.check(OPEN,"faded-90",HEAD,"faded-90",("included","older"))
        self.check(CLOSED,"faded-90",HEAD,"faded-90",("not_in_lineage","not_in_lineage"))
        self.check(OPEN,"faded-90",HEAD,"faded-90",("included","older"))

    def test_cycles_even_off_path_or_without_queries(self):
        for bad in ((("x","x"),),(("x","y"),("y","x")),
                    (("h",None),("x","y"),("y","z"),("z","x"))):
            for head in (None,"h"):
                with self.subTest(bad=bad,head=head),self.assertRaises(ValueError):
                    trace(bad,writer=None,head=head,reader=None)

    def test_long_off_path_cycle(self):
        n=1500
        bad=tuple((str(i),str((i+1)%n)) for i in range(n))
        with self.assertRaises(ValueError):
            trace((("h",None),)+bad,writer="h",head="h",reader="h")

    def test_exact_type_and_uniqueness_validation(self):
        class TupleChild(tuple): pass
        class StrChild(str): pass
        bads=(None, [], TupleChild(()), (None,), (("h",),), (["h",None],),
              (TupleChild(("h",None)),), (("h",None,0),), (("",None),),
              ((None,None),), ((True,None),), ((StrChild("h"),None),),
              (("h",False),), (("h",""),), (("h",StrChild("y")),),
              (("h",None),("h",None)), (("h",None),("h","y")))
        for bad in bads:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                trace(bad,writer=None,head=None,reader=None)
        for bad in ("",False,0,[],StrChild("a")):
            for w,h,r in ((bad,None,None),(None,bad,None),(None,None,bad)):
                with self.subTest(w=w,h=h,r=r),self.assertRaises(ValueError):
                    trace((),writer=w,head=h,reader=r)
