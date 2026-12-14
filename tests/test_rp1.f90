! Teste independente da rotina usada na bateria dos Casos 2 a 8.
program test_rp1
    implicit none
    integer, parameter :: mx=4, mbc=2, lo=1-mbc, hi=mx+mbc
    double precision :: c, a, b, ql(3,lo:hi), qr(3,lo:hi), aux(0,lo:hi)
    double precision :: wave(3,3,lo:hi), s(3,lo:hi), minus(3,lo:hi), plus(3,lo:hi)
    double precision :: jump(3)
    integer :: i, k
    common /cparam/ c, a, b

    c = 2.d0
    a = 1.d0
    b = -1.d0
    ! Bordas distintas detectam trocas de ql e qr e deslocamentos do índice.
    ql = 0.d0
    qr = 0.d0
    qr(:,0) = [1.d0, -2.d0, 3.d0]
    ql(:,1) = qr(:,0)                      ! estados iguais
    ql(:,2) = [4.d0, 0.d0, 0.d0]           ! salto estacionário
    qr(:,2) = [0.d0, -2.d0, -1.d0]         ! modo à esquerda
    ql(:,4) = [0.d0, -2.d0, 1.d0]          ! modo à direita
    qr(:,4) = [-3.d0, 5.d0, -1.d0]
    ql(:,5) = [2.d0, -3.d0, 2.d0]          ! salto misto
    call rp1(mx,3,3,0,mbc,mx,ql,qr,aux,aux,wave,s,minus,plus)
    do i = lo+1, hi
        jump = ql(:,i) - qr(:,i-1)
        call check(s(:,i), [-c, 0.d0, c], 'velocidades')
        call check(sum(wave(:,:,i),dim=2), jump, 'reconstrucao do salto')
        do k = 1, 3
            call check(flux(wave(:,k,i)), s(k,i)*wave(:,k,i), 'modo caracteristico')
        end do
        call check(minus(:,i), -c*wave(:,1,i), 'flutuacao negativa')
        call check(plus(:,i), c*wave(:,3,i), 'flutuacao positiva')
        call check(minus(:,i)+plus(:,i), flux(ql(:,i))-flux(qr(:,i-1)), 'saldo de fluxo')
    end do
    print *, 'rp1: OK'
contains
    function flux(q)
        double precision, intent(in) :: q(3)
        double precision :: flux(3)
        flux = [0.d0, -c*c*q(3), -q(2)]
    end function

    subroutine check(actual, expected, name)
        double precision, intent(in) :: actual(3), expected(3)
        character(*), intent(in) :: name
        if (.not. all(abs(actual-expected) < 1.d-12)) then
            print *, name, ' na interface ', i, ': ', actual, ' esperado ', expected
            error stop 1
        end if
    end subroutine
end program
