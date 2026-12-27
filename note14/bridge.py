"""Real constant tolerance exclusion, with a joint control/inductance box per row."""
from box import report
blocks=[(1255930,9266,9276,9273),
        (1255804,9274,9287,9281),
        (1255318,9286,9292,9286),
        (1256146,9289,9302,9298),
        (1255428,9300,9309,9308),
        (1255454,9305,9326,9320)]
def test():
    edge=9266
    for center,L,U,a in blocks:
        l,r,k,M=report(center,L,U,a)
        assert l<center*10**6<r and M>1777
        assert L<=edge<U
        edge=U
    assert edge==9326
if __name__=='__main__':test()
