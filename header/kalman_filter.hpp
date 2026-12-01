/*
* project   : https://github.com/Robin005cr/Professional_CPP
* file name : kalman_filter.hpp
* author    : Robin CR
* mail id   : robinchovallurraju@gmail.com
* LinkedIn  : https://www.linkedin.com/in/robin-cr/
* portfolio : https://robin005cr.github.io/
*
* Note : If any mistakes, errors, or inconsistencies are found in the code, please feel free to mail me.
* Suggestions for improvements or better methods are always welcome and appreciated.
* I value constructive feedback and aim to continuously improve the quality of the work.
*
*/
#include <iostream>
class KalmanFilter
{
    void predict(const Eigen::VectorXd& u, double dt);
    void correct(const Eigen::VectorXd& z,double dt);
};