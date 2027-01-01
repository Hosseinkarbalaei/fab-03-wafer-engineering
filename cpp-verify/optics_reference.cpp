// Independent analytic C++17 checks; illustrative quantities, not process validation.
#include <cmath>
#include <cassert>
#include <iostream>
#include <iomanip>
int main(){
 const double pi=std::acos(-1.0);
 int count=0;
 auto neq=[&](double a,double b,double eps=1e-11){assert(std::abs(a-b)<=eps*std::max(1.,std::max(std::abs(a),std::abs(b))));++count;};
 for(double lambda:{13.5,193.,365.})for(double na:{.33,.55,1.35}){
   double cd=.4*lambda/na,dof=.5*lambda/(na*na);
   neq(.4*lambda/(2*na),cd/2);
   neq(.5*lambda/(4*na*na),dof/4);
   double x=lambda/(2*na),u=2*pi*na*x/lambda;
   neq(std::pow(std::sin(u)/u,2),0);
 }
 for(double E:{0.,1.,5.,30.}){
  double f=-std::expm1(-E);assert(f>=0&&f<=1);++count;
  neq(100*.12*f,2*(50*.12*f));
 }
 neq(std::sqrt(193.*4000.),2*std::sqrt(193.*1000.));
 double rs=pi/std::log(2.)*2/1, rho=rs*100e-7;
 neq(rho,rs*1e-5);
 double kappa=6*(1-.28)*100e6*100e-9/(130e9*std::pow(500e-6,2));
 neq(kappa,6*.72*100e6*100e-9/(130e9*250000e-12));
 std::cout<<"PASS "<<count<<" C++ independent reference checks; example Rs="<<std::setprecision(12)<<rs<<" ohm/sq, rho="<<rho<<" ohm*cm, kappa="<<kappa<<" m^-1\n";
}
