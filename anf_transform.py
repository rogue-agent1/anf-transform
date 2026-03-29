#!/usr/bin/env python3
"""anf_transform - A-normal form transformation."""
import argparse

class Expr: pass
class Var(Expr):
    def __init__(s,n): s.name=n
    def __repr__(s): return s.name
class Lit(Expr):
    def __init__(s,v): s.value=v
    def __repr__(s): return str(s.value)
class Lam(Expr):
    def __init__(s,p,b): s.param,s.body=p,b
    def __repr__(s): return f"(lambda {s.param}: {s.body})"
class App(Expr):
    def __init__(s,f,a): s.fn,s.arg=f,a
    def __repr__(s): return f"({s.fn}({s.arg}))"
class BinOp(Expr):
    def __init__(s,o,l,r): s.op,s.left,s.right=o,l,r
    def __repr__(s): return f"({s.left} {s.op} {s.right})"
class Let(Expr):
    def __init__(s,n,v,b): s.name,s.val,s.body=n,v,b
    def __repr__(s): return f"(let {s.name} = {s.val} in {s.body})"
class If(Expr):
    def __init__(s,c,t,e): s.cond,s.then,s.else_=c,t,e
    def __repr__(s): return f"(if {s.cond} then {s.then} else {s.else_})"

_counter=0
def fresh(prefix="t"):
    global _counter;_counter+=1;return f"{prefix}{_counter}"

def is_atomic(e): return isinstance(e,(Var,Lit))

def anf(expr):
    if isinstance(expr,(Var,Lit)): return expr
    if isinstance(expr,Lam): return Lam(expr.param,anf(expr.body))
    if isinstance(expr,BinOp):
        bindings=[]
        def normalize(e):
            a=anf(e)
            if is_atomic(a): return a
            n=fresh();bindings.append((n,a));return Var(n)
        l=normalize(expr.left);r=normalize(expr.right)
        result=BinOp(expr.op,l,r)
        for n,v in reversed(bindings): result=Let(n,v,result)
        return result
    if isinstance(expr,App):
        bindings=[]
        def normalize(e):
            a=anf(e)
            if is_atomic(a): return a
            n=fresh();bindings.append((n,a));return Var(n)
        f=normalize(expr.fn);a=normalize(expr.arg)
        result=App(f,a)
        for n,v in reversed(bindings): result=Let(n,v,result)
        return result
    if isinstance(expr,Let): return Let(expr.name,anf(expr.val),anf(expr.body))
    if isinstance(expr,If): return If(anf(expr.cond),anf(expr.then),anf(expr.else_))
    return expr

def main():
    p=argparse.ArgumentParser(description="ANF transformation");args=p.parse_args()
    global _counter
    tests=[
        ("(1+2)*(3+4)",BinOp("*",BinOp("+",Lit(1),Lit(2)),BinOp("+",Lit(3),Lit(4)))),
        ("f(g(x))",App(Var("f"),App(Var("g"),Var("x")))),
        ("(a+b)+(c+d)",BinOp("+",BinOp("+",Var("a"),Var("b")),BinOp("+",Var("c"),Var("d")))),
    ]
    print("A-Normal Form Transformation:\n")
    for desc,expr in tests:
        _counter=0;result=anf(expr)
        print(f"  Source: {desc}")
        print(f"  ANF:   {result}\n")

if __name__=="__main__":
    main()
