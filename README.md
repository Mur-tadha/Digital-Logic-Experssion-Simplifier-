# Digital-Logic-Experssion-Simplifier-

This project was and still is the most complex project I have ever done. One reason is that I literally started learning Python less than a year before I started this project, so I was very new to everything in general. The project itself started two years ago when I first took the Digital Logic class, and it took me months to finish.

The idea of the project was to simplify Boolean expressions without using any libraries at all, while also telling the user step by step what happened and which Boolean law was used.

If you are not familiar with Boolean expressions, they look like this:

F = AB'(B+A)+AC+D

And we can simplify it to:

F = AB'+AC+D

You can think of it the same way as in math, when we are given some kind of function or expression and need to simplify it.

The program overall takes the user's input, checks for any errors, separates the OR, AND, and NOT operations to better understand the structure of the expression, and then uses different functions to find the shortest possible expression.
