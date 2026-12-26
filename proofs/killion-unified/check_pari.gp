\\ E47 in PARI/GP: exact integers, by characteristic polynomial.
need(ok, what) = if(!ok, print("[FAIL] ", what); quit(1), print("[PASS] PARI: ", what));
I5 = matid(5); J = matid(125);
kr2(a, b) = matrix(#a*#b, #a*#b, i, j, a[(i-1)\#b+1, (j-1)\#b+1] * b[(i-1)%#b+1, (j-1)%#b+1]);
kr(a, b, c) = kr2(kr2(a, b), c);
T(a) = kr(a, I5, I5) + kr(I5, a, I5) + kr(I5, I5, a);
z = T(matdiagonal([2, 1, 0, -1, -2])); u = T(matrix(5, 5, i, j, if(j == i+1, 5-i))); l = T(matrix(5, 5, i, j, if(i == j+1, j)));
C = z^2 + z + l*u; K = (C - 6*J)*(C - 30*J); A = K^2;
need(charpoly(C, 'x) == 'x*('x-2)^9*('x-6)^25*('x-12)^28*('x-20)^27*('x-30)^22*('x-42)^13, "charpoly(C) = x (x-2)^9 (x-6)^25 (x-12)^28 (x-20)^27 (x-30)^22 (x-42)^13");
need(#matker(K) == 47, "dim ker K = 47");
P = prod(i = 1, 5, J - A/[11664, 12544, 19600, 32400, 186624][i], J); G = J - A/99144;
need(P^2 == P && trace(P) == 47 && P*G == P && G*P == P, "P^2 = P, tr P = 47, P G = G P = P");
W = kr(matdiagonal([1, 4, 6, 4, 1]), matdiagonal([1, 4, 6, 4, 1]), matdiagonal([1, 4, 6, 4, 1])); need(W*C == C~*W, "C is self-adjoint");
S = W*((15/17)^2*(J - P) - (G - P)^2); need(S == S~ && qfsign(S)[2] == 0, "(15/17)^2 |z|^2 - |G z|^2 >= 0 whenever P z = 0");
print("ALL PARI CHECKS PASSED."); quit(0);
