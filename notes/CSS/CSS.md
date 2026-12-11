<!-- source: pdf -->

CSS
By Dr. Gagandeep Kaur

CASCADING STYLE SHEETS(CSS)
Cascading Style Sheet(CSS) is used to set the style in web pages that contain HTML elements. It sets the background color,
font-size, font-family, color, … etc property of elements on a web page.
• CSS stands for Cascading Style Sheet.
• CSS is used to design HTML tags.
• CSS is a widely used language on the web.
• HTML, CSS and JavaScript are used for web designing. It helps the web designers to apply style on HTML tags.
There are three types of CSS which are given below:
Inline CSS
Internal or Embedded CSS
External CSS
By Dr. Gagandeep Kaur

INLINE CSS
Inline CSS: Inline CSS contains the CSS property in the body section attached with element is known as inline CSS. This
kind of style is specified within an HTML tag using the style attribute.
Example:-
<!DOCTYPE html>
<html>
<head>
<title>Inline CSS</title>
</head>
<body>
<p style = "color:#009900; font-size:50px;font-style:italic; text-align:center;"> Welcome to CSE MITS Gwalior </p>
</body>
</html>
By Dr. Gagandeep Kaur

INTERNAL OR EMBEDDED CSS
Internal or Embedded CSS: This can be used when a single HTML document must be styled uniquely. The CSS rule set
should be within the HTML file in the head section i.e the CSS is embedded within the HTML file.
Example:-
<!DOCTYPE html>
<html>
<head>
<title>Internal CSS</title>
<style>
p{
text-align: center;
color: blue;
}
</style>
</head>
<body>
<p> Welcome to MITS</p>
</body>
</html>
By Dr. Gagandeep Kaur

EXTERNAL CSS
External CSS: External CSS contains separate CSS file which contains only style property with the help of tag attributes
(For example class, id, heading, … etc). CSS property written in a separate file with .css extension and should be linked to
the HTML document using link tag. This means that for each element, style can be set only once and that will be applied
across web pages.
Example:-
p{
text-align: center;
color: blue;
}
⚫ link tag is used to link the external style sheet with the html web page.
⚫ href attribute is used to specify the location of the external style sheet file.
<link rel="stylesheet" href="custom.css"/>
By Dr. Gagandeep Kaur

CSS Selector
CSS selectors are used to select the content you want to style. Selectors are the part of CSS rule set. CSS selectors 
select HTML elements according to its id, class, type, attribute etc.
There are several different types of selectors in CSS.
1. CSS Element Selector
2. CSS Id Selector
3. CSS Class Selector
4. CSS Universal Selector
5. CSS Group Selector
By Dr. Gagandeep Kaur

CSS Element Selector
The element selector selects the HTML element by name.
<!DOCTYPE html>
<html>
<head>
<style>
p{
text-align: center;
color: blue;
}
</style>
</head>
<body>
<p>This style will be applied on every paragraph.</p>
<p id="para1">Me too!</p>
<p>And me!</p>
</body>
</html>
By Dr. Gagandeep Kaur

CSS Id Selector
The id selector selects the id attribute of an HTML element to select a specific element. An id is always unique within the page so 
it is chosen to select a single, unique element.
It is written with the hash character (#), followed by the id of the element.
<!DOCTYPE html>
<html>
<head>
<style>
#para1 {
text-align: center;
color: blue;
}
</style>
</head>
<body>
<p id="para1">Hello & Welcome MITS</p>
<p>This paragraph will not be affected.</p>
</body>
</html>
By Dr. Gagandeep Kaur

CSS Class Selector
The class selector selects HTML elements with a specific class attribute. It is used with a period character . (full stop 
symbol) followed by the class name.
<!DOCTYPE html>
<html>
<head>
<style>
.center {
text-align: center;
color: blue;
}
</style>
</head>
<body>
<h1 class="center">This heading is blue and center-aligned.</h1>
<p class="center">This paragraph is blue and center-aligned.</p>
</body>
</html>
By Dr. Gagandeep Kaur

1.<!DOCTYPE html>
2.<html>
3.<head>
4.<style>
5.p.center {
6. text-align: center;
7. color: blue;
8.}
9.</style>
10.</head>
11.<body>
12.<h1 class="center">This heading is not affected</h1>
13.<p class="center">This paragraph is blue and center-
aligned.</p>
14.</body>
15.</html>
By Dr. Gagandeep Kaur

CSS Universal Selector
The universal selector is used as a wildcard character. It selects all the elements on the pages.
<!DOCTYPE html>
<html>
<head>
<style>
* {
color: green;
font-size: 20px;
}
</style>
</head>
<body>
<h2>This is heading</h2>
<p>This style will be applied on every paragraph.</p>
<p id="para1">Me too!</p>
<p>And me!</p>
</body>
</html>
By Dr. Gagandeep Kaur

CSS Group Selector
The grouping selector is used to select all the elements with the same style definitions.
Grouping selector is used to minimize the code. Commas are used to separate each selector in grouping.
Let's see the CSS code without group selector.
h1 {
text-align: center;
color: red;
}
h2 {
text-align: center;
color: red;
}
p {
text-align: center;
color: red;
}
h1, h2, p {
text-align: center;
color: red;
}
By Dr. Gagandeep Kaur

CSS Properties
By Dr. Gagandeep Kaur

CSS Background
CSS background property is used to define the background effects on element. There are 5 CSS 
background properties that affects the HTML elements:
1. background-color
2. background-image
3. background-repeat
4. background-attachment
5. background-position
By Dr. Gagandeep Kaur

1.<!DOCTYPE html>
2.<html>
3.<head>
4.<style>
5.h1, h2, p {
6. text-align: center;
7. color: blue;
8.}
9.</style>
10.</head>
11.<body>
12.<h1>Hello MITS</h1>
13.<h2>Hello CSE DEPARTMENT</h2>
14.<p>This is a paragraph.</p>
15.</body>
16.</html>
By Dr. Gagandeep Kaur

CSS background-color
The background-color property is used to specify the background color of the element.
<!DOCTYPE html>
<html>
<head>
<style>
h2,p{
background-color: #b0d4de;
}
</style>
</head>
<body>
<h2>My first CSS page.</h2>
<p>Hello MITS. This is an example of CSS background-color.</p>
</body>
</html>
By Dr. Gagandeep Kaur

CSS background-image
The background-image property is used to set an image as a background of an element. By default the image 
covers the entire element. You can set the background image for a page like this.
<!DOCTYPE html>
<html>
<head>
<style>
body {
background-image: url("paper1.gif");
margin-left:100px;
}
</style>
</head>
<body>
<h1>Hello MITS</h1>
</body>
</html>
By Dr. Gagandeep Kaur

CSS background-repeat
By default, the background-image property repeats the background image horizontally and vertically. Some images 
are repeated only horizontally or vertically.
The background looks better if the image repeated horizontally only.
<!DOCTYPE html>
<html>
<head>
<style>
body {
background-image: url("gradient_bg.png");
background-repeat: repeat-x;
}
</style>
</head>
<body>
<h1>Hello MITS</h1>
</body>
</html>
By Dr. Gagandeep Kaur

1.<!DOCTYPE html>
2.<html>
3.<head>
4.<style>
5.body {
6. background-image: url("gradient_bg.png");
7. background-repeat: repeat-y;
8.}
9.</style>
10.</head>
11.<body>
12.<h1>Hello MITS</h1>
13.</body>
14.</html>
By Dr. Gagandeep Kaur

CSS background-attachment
The background-attachment property is used to specify if the background image is fixed or scroll with the rest of 
the page in browser window. If you set fixed the background image then the image will not move during scrolling 
in the browser. Let?s take an example with fixed background image.
<!DOCTYPE html>
<html>
<head>
<style>
body  {
background: white url('bbb.gif');
background-repeat: no-repeat;
background-attachment: fixed;
margin-left:200px;
}
</style>
</head>
By Dr. Gagandeep Kaur

<body>
<p>This is a fixed background-image. Scroll down the page.</p>
<p>This is a fixed background-image. Scroll down the page.</p>
<p>This is a fixed background-image. Scroll down the page.</p>
<p>This is a fixed background-image. Scroll down the page.</p>
<p>This is a fixed background-image. Scroll down the page.</p>
<p>This is a fixed background-image. Scroll down the page.</p>
<p>This is a fixed background-image. Scroll down the page.</p>
<p>This is a fixed background-image. Scroll down the page.</p>
<p>This is a fixed background-image. Scroll down the page.</p>
<p>This is a fixed background-image. Scroll down the page.</p>
<p>This is a fixed background-image. Scroll down the page.</p>
<p>This is a fixed background-image. Scroll down the page.</p>
<p>This is a fixed background-image. Scroll down the page.</p>
<p>This is a fixed background-image. Scroll down the page.</p>
<p>This is a fixed background-image. Scroll down the page.</p>
<p>This is a fixed background-image. Scroll down the page.</p>
<p>This is a fixed background-image. Scroll down the page.</p>
<p>This is a fixed background-image. Scroll down the page.</p>
<p>If you do not see any scrollbars, Resize the browser window.</p>
</body>
</html> 
By Dr. Gagandeep Kaur

The background-position property is used to define the initial position of the background
image. By default, the background image is placed on the top-left of the webpage.
You can set the following positions:
1.center
2.top
3.bottom
4.left
5.right
CSS BACKGROUND POSITION
By Dr. Gagandeep Kaur

<!DOCTYPE html>
<html>
<head>
<style>
body  {
background: white url('good-morning.jpg');
background-repeat: no-repeat;
background-attachment: fixed;
background-position: center;   
}
</style>
</head>
<body>
<p>This is a fixed background-image positioned at center.</p>
</body>
</html> 
By Dr. Gagandeep Kaur

CSS Border
The CSS border is a shorthand property used to set the border on an element.
The CSS border properties are use to specify the style, color and size of the border of an element. The CSS border 
properties are given below:
• border-style
• border-color
• border-width
• border-radius
By Dr. Gagandeep Kaur

1) CSS border-style
The Border style property is used to specify the border type
which you want to display on the web page.
There are some border style values which are used with
border-style property to define a border.
Value Description
none It doesn't define any border.
dotted It is used to define a dotted border.
dashed It is used to define a dashed border.
solid It is used to define a solid border.
double It defines two borders wIth the same border-width value.
groove It defines a 3d grooved border. effect is generated according to border-color value.
ridge It defines a 3d ridged border. effect is generated according to border-color value.
inset It defines a 3d inset border. effect is generated according to border-color value.
outset It defines a 3d outset border. effect is generated according to border-color value.
By Dr. Gagandeep Kaur

1.<!DOCTYPE html>
2.<html>
3.<head>
4.<style>
5.p.none {border-style: none;}
6.p.dotted {border-style: dotted;}
7.p.dashed {border-style: dashed;}
8.p.solid {border-style: solid;}
9.p.double {border-style: double;}
10.p.groove {border-style: groove;}
11.p.ridge {border-style: ridge;}
12.p.inset {border-style: inset;}
13.p.outset {border-style: outset;}
14.p.hidden {border-style: hidden;}
15.</style>
16.</head>
By Dr. Gagandeep Kaur

1.<body>
2.<p class="none">No border.</p>
3.<p class="dotted">A dotted border.</p>
4.<p class="dashed">A dashed border.</p>
5.<p class="solid">A solid border.</p>
6.<p class="double">A double border.</p>
7.<p class="groove">A groove border.</p>
8.<p class="ridge">A ridge border.</p>
9.<p class="inset">An inset border.</p>
10.<p class="outset">An outset border.</p>
11.<p class="hidden">A hidden border.</p>
12.</body>
13.</html>
By Dr. Gagandeep Kaur

2) CSS border-width
The border-width property is used to set the border's width. It
is set in pixels. You can also use the one of the three pre-
defined values, thin, medium or thick to set the width of the
border
<!DOCTYPE html>
<html>
<head>
<style>
p.one {
border-style: solid;
border-width: 5px;
}
p.two {
border-style: solid;
border-width: medium;
}
p.three {
border-style: solid;
border-width: 1px;
}
</style>
</head>
By Dr. Gagandeep Kaur

<body>
<p class="one">Write your text here.</p>
<p class="two">Write your text here.</p>
<p class="three">Write your text here.</p>
</body>
</html>
By Dr. Gagandeep Kaur

3) CSS border-color
There are three methods to set the color of the border.
•Name: It specifies the color name. For example: "red".
•RGB: It specifies the RGB value of the color. For example: "rgb(255,0,0)".
•Hex: It specifies the hex value of the color. For example: "#ff0000".
There is also a border color named "transparent". If the border color is not set it is
inherited from the color property of the element.
By Dr. Gagandeep Kaur

<!DOCTYPE html>
<html>
<head>
<style>
p.one {
border-style: solid;
border-color: red;
}
p.two {
border-style: solid;
border-color: #98bf21;
} 
</style>
</head>
<body>
<p class="one">This is a solid red border</p>
<p class="two">This is a solid green border</p>
</body>
</html>
By Dr. Gagandeep Kaur

CSS border-radius property
This CSS property sets the rounded borders and provides the rounded 
corners around an element, tags, or div. It defines the radius of the corners 
of an element.
It is shorthand for border top-left-radius, border-top-right-radius, border-
bottom-right-radius and border-bottom-left-radius. It gives the rounded 
shape to the corners of the border of an element. We can specify the 
border for all four corners of the box in a single declaration using the 
border-radius. The values of this property can be defined in percentage or 
length units.
This CSS property includes the properties that are tabulated as follows:
By Dr. Gagandeep Kaur

If the bottom-left value is omitted, then it will be same as the top-right. If 
the value of bottom-right is eliminated, then it will be same as the top-left. 
Similarly, if top-right is eliminated, then it will be the same as top-left.
Let's see what happens when we provide a single value, two values, three 
values, and four values to this property.
If we provide a single value (such as border-radius: 30px;) to this property, it 
will set all corners to the same value.
When we specify two values (such as border-radius: 20% 10% ;), then the 
first value will be used for the top-left and bottom-right corners, and the 
second value will be used for the top-right and bottom-left corners.
When we use three values (such as border-radius: 10% 30% 20%;) then the 
first value will be used for the top-left corner, the second value will be 
applied on top-right, and bottom-left corners and the third value will be 
applied to the bottom-right corner.
Similarly, when this property has four values (border-radius: 10% 30% 20% 
40%;) then the first value will be the radius of top-left, the second value will 
be used for the top-right, the third value will be applied on bottom-right, and 
the fourth value is used for bottom-left.
By Dr. Gagandeep Kaur

Syntax
1.border-radius: 1-4 length | % / 1-4 length | % | inherit | initial;
Property values
length: It defines the shape of the corners. It denotes the size of the radius using
length values. Its default value is 0. It does not allow negative values.
percentage: It denotes the size of the radius in percentage. It also does not allow
negative values.
By Dr. Gagandeep Kaur

Property Description
border-top-left-radius It is used to set the border-radius for the top-left 
corner
border-top-right-radius It is used to set the border-radius for the top-
right corner
border-bottom-right-radius It is used to set the border-radius for the 
bottom-right corner
border-bottom-left-radius It is used to set the border-radius for the 
bottom-left corner
By Dr. Gagandeep Kaur

<!DOCTYPE html>
<html>
<head>
<title> CSS border-radius </title>
<style>
div {
padding: 50px;
margin: 20px;
border: 6px ridge red;
width: 300px;
float: left;
height: 150px;
}
p{
font-size: 25px;
}
#one {
border-radius: 90px;
background: lightgreen;
}
#two {
border-radius: 25% 10%;
background: orange;
}
#three {
border-radius: 35px 10em 10%;
background: cyan;
}
#four {
border-radius: 50px 50% 50cm 50em;
background: lightblue;
}
</style>
</head> By Dr. Gagandeep Kaur

<body>
<div id = "one">
<h2> Welcome to MITS Gwalior </h2>
<p> border-radius: 90px; </p>
</div>
<div id = "two">
<h2> Welcome to MITS Gwalior </h2>
<p> border-radius: 25% 10%; </p>
</div>
<div id = "three">
<h2> Welcome to MITS Gwalior </h2>
<p> border-radius: 35px 10em 10%; </p>
</div>
<div id = "four">
<h2>Welcome to MITS Gwalior </h2>
<p>border-radius: 50px 50% 50cm 50em;</p>
</div>
</body>
</html>
By Dr. Gagandeep Kaur

border-top-left-radius
It sets the border radius for the top-left corner.
<!DOCTYPE html>
<html>
<head>
<title> CSS border-radius </title>
<style>
#left {
border-top-left-radius: 250px;
background: lightgreen;
padding: 50px;
border: 6px ridge red;
width: 300px;
height: 200px;
font-size: 25px;
}
</style>
</head>
By Dr. Gagandeep Kaur

<body>
<center>
<div id = "left">
<h2>Welcome to MITS Gwalior</h2>
<p>border-top-left-radius: 250px;</p>
</div>
</center>
</body>
</html>
By Dr. Gagandeep Kaur

border-radius for the top-right corner.
<!DOCTYPE html>
<html>
<head>
<style>
#left {
border-top-right-radius: 50%;
background: lightgreen;
padding: 50px;
border: 6px ridge red;
width: 300px;
height: 200px;
font-size: 25px;
}
</style>
</head>
By Dr. Gagandeep Kaur

<body>
<center>
<div id = "left">
<h2>Welcome to the MITS Gwalior</h2>
<p>border-top-right-radius: 50%;</p>
</div>
</center>
</body>
</html>
By Dr. Gagandeep Kaur

Example- border-bottom-right-radius
It sets the border-radius for the bottom-right corner.
<!DOCTYPE html>
<html>
<head>
<style>
#left {
border-bottom-right-radius: 50%;
background: lightgreen;
padding: 50px;
border: 6px ridge red;
width: 300px;
height: 200px;
font-size: 25px;
}
</style>
</head>
By Dr. Gagandeep Kaur

<body>
<center>
<div id = "left">
<h2>Welcome to MITS</h2>
<p>border-bottom-right-radius: 50%;</p>
</div>
</center>
</body>
</html>
By Dr. Gagandeep Kaur

border-bottom-left-radius
It sets the border-radius for the bottom-left corner.
<!DOCTYPE html>
<html>
<head>
<style>
#left {
border-bottom-left-radius: 50%;
background: lightgreen;
padding: 50px;
border: 6px ridge red;
width: 300px;
height: 200px;
font-size: 25px;
}
</style>
</head>
By Dr. Gagandeep Kaur

<body>
<center>
<div id = "left">
<h2>Welcome to MITS Gwalior</h2>
<p>border-bottom-left-radius: 50%;</p>
</div>
</center>
</body>
</html>
By Dr. Gagandeep Kaur

CSS border-collapse property
This CSS property is used to set the border of the table cells and specifies whether the table cells share the separate or common 
border.
This property has two main values that are separate and collapse. When it is set to the value separate, the distance between the 
cells can be defined using the border-spacing property. When the border-collapse is set to the value collapse, then 
the inset value of border-style property behaves like groove, and the outset value behaves like ridge.
Syntax :-
border-collapse: separate | collapse | initial | inherit;
Property Values
separate: It is the default value that separates the border of the table cell. Using this value, each cell will display its own border.
collapse: This value is used to collapse the borders into a single border. Using this, two adjacent table cells will share a border. 
When this value is applied, the border-spacing property does not affect.
initial: It sets the property to its default value.
inherit: It inherits the property from its parent element.
Now, let's understand this CSS property by using some examples. In the first example, we are using the separate value of 
the border-collapse property. In the second example, we are using the collapse value of the border-collapse property.
By Dr. Gagandeep Kaur

CSS border-collapse property 
Example:
<!DOCTYPE html>
<html>
<head>
<title> border-spacing property </title>
<style>
table{
border: 2px solid blue;
text-align: center;
font-size: 20px;
background-color: lightgreen;
}
th{
border: 5px solid red;
background-color: yellow;
}
td{
border: 5px solid violet;
background-color: cyan;
}
#space{
border-collapse: separate;
border-spacing: 45px;
}
</style>
</head>
<body>
<h1> The border-spacing Property </h1>
<h2> border-spacing: 45px; </h2>
<table id = "space">
<tr>
<th> First_Name </th>
<th> Last_Name </th>
<th> Subject </th>
<th> Marks </th>
</tr>
<tr>
<td> James </td>
<td> Gosling </td>
<td> Maths </td>
<td> 92 </td>
</tr>
<tr>
<td> Alan </td>
<td> Rickman </td>
<td> Maths </td>
<td> 89 </td>
</tr>
</table>
</body>
</html>By Dr. Gagandeep Kaur

CSS border-spacing property
This CSS property is used to set the distance between the borders of the adjacent cells in the table. It applies only 
when the border-collapse property is set to separate. There will not be any space between the borders if 
the border-collapse is set to collapse.
It can be defined as one or two values for determining the vertical and horizontal spacing.
When only one value is specified, then it sets both horizontal and vertical spacing.
When we use the two-value syntax, then the first one is used to set the horizontal spacing (i.e., the space between 
the adjacent columns), and the second value sets the vertical spacing (i.e., the space between the adjacent rows).
Syntax:-
border-spacing: length | initial | inherit;
length: This value sets the distance between the borders of the adjacent table cells in px, cm, pt, etc. Negative 
values are not allowed.
initial: It sets the property to its default value.
inherit: It inherits the property from its parent element.
By Dr. Gagandeep Kaur

CSS border-spacing property
Example:
<!DOCTYPE html>
<html>
<head>
<title> border-spacing property </title>
<style>
table{
border: 2px solid blue;
text-align: center;
font-size: 20px;
background-color: lightgreen;
}
th{
border: 5px solid red;
background-color: yellow;
}
td{
border: 5px solid violet;
background-color: cyan;
}
#space{
border-collapse: separate;
border-spacing: 45px;
}
</style>
</head>
<body>
<h1> The border-spacing Property </h1>
<h2> border-spacing: 45px; </h2>
<table id = "space">
<tr>
<th> First_Name </th>
<th> Last_Name </th>
<th> Subject </th>
<th> Marks </th>
</tr>
<tr>
<td> James </td>
<td> Gosling </td>
<td> Maths </td>
<td> 92 </td>
</tr>
<tr>
<td> Alan </td>
<td> Rickman </td>
<td> Maths </td>
<td> 89 </td>
</tr>
</table>
</body>
</html>By Dr. Gagandeep Kaur

MARGIN
CSS margion properties are used to create space around elements, outside of any defined borders.
• Margin-top
• Margin-right
• Margion-bottom
• Margion-left
All the margin properties can have the following values:
• auto - the browser calculates the margin
• length - specifies a margin in px, pt, cm, etc.
• % - specifies a margin in % of the width of the containing element
• inherit - specifies that the margin should be inherited from the parent element
p {
top right bottom left
margin: 25px 50px 75px 100px;
}
By Dr. Gagandeep Kaur

MARGIN
<!DOCTYPE html>
<html>
<head>
<style>
div {
border: 1px solid black;
margin: 25px 50px 75px 100px;
background-color: lightblue;
}
</style>
</head>
<body>
<div>This div element has a top margin of 25px, a right margin of 50px, a bottom margin of 75px, and a left margin of 100px.</div>
<hr>
</body>
</html>
By Dr. Gagandeep Kaur

MARGIN
• Margin property has four values:
margin: 25px 50px 75px 100px;
top margin is 25px
right margin is 50px
bottom margin is 75px
left margin is 100px
• Margin property has three values:
margin: 25px 50px 75px;
top margin is 25px
right and left margins are 50px
bottom margin is 75px
• Margin property has two values:
margin: 25px 50px;
top and bottom margins are 25px
right and left margins are 50px
• If margin property has one value:
margin: 25px;
all four margins are 25px.
By Dr. Gagandeep Kaur

MARGIN VALUES
Auto value : You can set the margin property to auto to horizontally center the element within 
its container. The element will then take up the specified width, and the remaining space will be 
split equally between the left and right margins.
Inherit Value : inherited from the parent element.
By Dr. Gagandeep Kaur

MARGIN COLLAPSE
• Top and bottom margins of elements are sometimes collapsed into a single margin that is equal to 
the largest of the two margins.
• This does not happen on left and right margins! Only top and bottom margins!
Look at the following example:
h1 {
margin: 0 0 50px 0;
}
h2 {
margin: 20px 0 0 0;
}
In the example above, the <h1> element has a bottom margin of 50px and the <h2> element has a 
top margin set to 20px.
Common sense would seem to suggest that the vertical margin between the <h1> and the <h2> 
would be a total of 70px (50px + 20px). But due to margin collapse, the actual margin ends up being 
50px.
By Dr. Gagandeep Kaur

MARGIN COLLAPSE EXAMPLE
<!DOCTYPE html>
<html>
<head>
<style>
h1 {
margin: 0 0 50px 0;
}
h2 {
margin: 20px 0 0 0;
}
</style>
</head>
<body>
<p>In this example the h1 element has a bottom margin of 50px and the h2 element has a top margin of 20px. Then, the vertical
margin between h1 and h2 should have been 70px (50px + 20px). However, due to margin collapse, the actual margin ends up 
being 50px.</p>
<h1>Heading 1</h1>
<h2>Heading 2</h2>
</body>
</html>
By Dr. Gagandeep Kaur

MARGIN PROPERTIES
Property Description
margin A shorthand property for setting the margin properties in one declaration
margin-bottom Sets the bottom margin of an element
margin-left Sets the left margin of an element
margin-right Sets the right margin of an element
margin-top Sets the top margin of an element
By Dr. Gagandeep Kaur

PADDING
Padding properties are used to generate space around an element's content, inside of any defined 
borders.
CSS has properties for specifying the padding for each side of an element:
• Padding-top
• Padding-right
• Padding-bottom
• Padding-left
All the padding properties can have the following values:
• length - specifies a padding in px, pt, cm, etc.
• % - specifies a padding in % of the width of the containing element
• inherit - specifies that the padding should be inherited from the parent element
Note: Negative values are not allowed.
By Dr. Gagandeep Kaur

PADDING EXAMPLE
<!DOCTYPE html>
<html>
<head>
<style>
div {
border: 1px solid black;
background-color: lightblue;
padding-top: 50px;
padding-right: 30px;
padding-bottom: 50px;
padding-left: 80px;
}
</style>
</head>
<body>
<h2>Using individual padding properties</h2>
<div>This div element has a top padding of 50px, a right padding of 30px, a bottom padding of 50px, and a left padding of 
80px.</div>
</body>
</html>
By Dr. Gagandeep Kaur

PADDING
• If the padding property has four values:
padding: 25px 50px 75px 100px;
top padding is 25px
right padding is 50px
bottom padding is 75px
left padding is 100px
• If the padding property has three values:
padding: 25px 50px 75px;
top padding is 25px
right and left paddings are 50px
bottom padding is 75px
• If the padding property has two values:
padding: 25px 50px;
top and bottom paddings are 25px
right and left paddings are 50px
• If the padding property has one value:
padding: 25px;
all four paddings are 25px
By Dr. Gagandeep Kaur

PADDING
Property Description
padding A shorthand property for setting all the padding properties in one 
declaration
padding-bottom Sets the bottom padding of an element
padding-left Sets the left padding of an element
padding-right Sets the right padding of an element
padding-top Sets the top padding of an element
By Dr. Gagandeep Kaur

HEIGHT AND WIDTH
Height and Width properties are used to set the height and width of an element.
The height and width properties do not include padding, borders, or margins. It sets the height/width 
of the area inside the padding, border, and margin of the element.
Height and Width properties may have the following values:
• Auto - This is default. The browser calculates the height and width
• Length - Defines the height/width in px, cm etc.
• % - Defines the height/width in percent of the containing block
• Inititial - Sets the height/width to its default value
• Inherit - The height/width will be inherited from its parent value
By Dr. Gagandeep Kaur

HEIGHT AND WIDTH
<!DOCTYPE html>
<html>
<head>
<style>
section {
height: 200px;
width: 50%;
background-color: blue;
}
</style>
</head>
<body>
<section>
<h2>Set the height and width of an element</h2>
<p>This div element has a height of 200px and a width of 50%:</p>
</section>
</body>
</html>
By Dr. Gagandeep Kaur

HEIGHT AND WIDTH
Property Description
height Sets the height of an element
max-height Sets the maximum height of an element
max-width Sets the maximum width of an element
min-height Sets the minimum height of an element
min-width Sets the minimum width of an element
width Sets the width of an element
By Dr. Gagandeep Kaur

BOX MODEL
By Dr. Gagandeep Kaur

BOX MODEL
Explanation of the different parts:
• Content - The content of the box, where text and images appear
• Padding - Clears an area around the content. The padding is transparent
• Border - A border that goes around the padding and content
• Margin - Clears an area outside the border. The margin is transparent
The box model allows us to add a border around elements, and to define space between elements.
By Dr. Gagandeep Kaur

BOX MODEL EXAMPLE
<!DOCTYPE html>
<html>
<head>
<style>
div {
background-color: lightgrey;
width: 300px;
border: 15px solid green;
padding: 50px;
margin: 20px;
}
</style>
</head>
<body>
<div>This text is the content of the box. We have added a 50px padding, 20px margin and a 15px green 
border. Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo
consequat. Duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore eu fugiat nulla pariatur. 
Excepteur sint occaecat cupidatat non proident, sunt in culpa qui officia deserunt mollit anim id est
laborum.</div>
</body>
</html>
By Dr. Gagandeep Kaur

OUTLINE
An outline is a line that is drawn around elements, OUTSIDE the borders, to make the element "stand out".
CSS has the following outline properties:
• Outline-style : property specifies the style of the outline
• Outline-color : property is used to set the color of the outline.
• Outline-width : property specifies the width of the outline.
• Outline-offset : property adds space between an outline and the edge/border of an element.
• Outline : An outline is a line that is drawn around elements, OUTSIDE the borders, to make the element "stand 
out".
By Dr. Gagandeep Kaur

OUTLINE STYLE
Outline-style property specifies the style of the outline, and can have one of the following values:
• Dotted - Defines a dotted outline
• Dashed - Defines a dashed outline
• Solid - Defines a solid outline
• Double - Defines a double outline
• Groove - Defines a 3D grooved outline
• Ridge - Defines a 3D ridged outline
• Inset - Defines a 3D inset outline
• Outset - Defines a 3D outset outline
• None - Defines no outline
• Hidden - Defines a hidden outline
By Dr. Gagandeep Kaur

TEXT
• Text color
• Text alignment
• Text decoration
• Text transformation
• Text spacing
• Text shadow
By Dr. Gagandeep Kaur

TEXT COLOR
<!DOCTYPE html>
<html>
<head>
<style>
body {
color: blue;
}
h1 {
color: green;
}
</style>
</head>
<body>
<h1>This is heading 1</h1>
<p>This is an ordinary paragraph. Notice that this text is blue. The default text color for a page 
is defined in the body selector.</p>
<p>Another paragraph.</p>
</body>
</html> By Dr. Gagandeep Kaur

TEXT ALIGNMENT
<!DOCTYPE html>
<html>
<head>
<style>
h1 {
text-align: center;
}
h2 {
text-align: left;
}
h3 {
text-align: right;
}
p {
text-align: justify;
}
</style>
</head>
<body>
<h1>Heading 1 (center)</h1>
<h2>Heading 2 (left)</h2>
<h3>Heading 3 (right)</h3>
<p>In my younger and more vulnerable years my father gave me some advice that I've been turning over in my mind ever 
since. 'Whenever you feel like criticizing anyone,' he told me, 'just remember that all the people in this world haven't had the
advantages that you've had.'</p>
</body>
</html>
By Dr. Gagandeep Kaur

TEXT ALIGNMENT
<!DOCTYPE html>
<html>
<head>
<style>
top {
vertical-align: top;
}
middle {
vertical-align: middle;
}
bottom {
vertical-align: bottom;
}
</style>
</head>
<body>
<p>An <img src=" xyz.png " alt="" width="270" height="50"> image with a default alignment.</p><br>
<p>An <img class="top" src=" xyz.png " alt="" width="270" height="50"> image with a top alignment.</p><br>
<p>An <img class="middle" src=“xyz.png" alt="" width="270" height="50"> image with a middle alignment.</p><br>
<p>An <img class="bottom" src=" xyz.png " alt="" width="270" height="50"> image with a bottom alignment.</p>
</body>
</html>
By Dr. Gagandeep Kaur

TEXT DECORATION
<!DOCTYPE html>
<html>
<head>
<style>
h1 {
text-decoration: overline;
}
h2 {
text-decoration: line-through;
}
h3 {
text-decoration: underline;
}
h4 {
text-decoration: none;
}
</style>
</head>
<body>
<h1>This is heading 1</h1>
<h2>This is heading 2</h2>
<h3>This is heading 3</h3>
<h4>This is heading 4</h4>
</body>
</html> By Dr. Gagandeep Kaur

TEXT TRANSFORMATION
<!DOCTYPE html>
<html>
<head>
<style>
p.uppercase {
text-transform: uppercase;
}
p.lowercase {
text-transform: lowercase;
}
p.capitalize {
text-transform: capitalize;
}
</style>
</head>
<body>
<p class="uppercase">This is some text.</p>
<p class="lowercase">This is some text.</p>
<p class="capitalize">This is some text.</p>
</body>
</html>
By Dr. Gagandeep Kaur

TEXT SPACING
• Text Indentation
h1 {
text-indent: 50px;
}
• Letter Spacing
h2 {
letter-spacing: 3px;
}
• Line Height
h3 {
line-height: 0.8;
}
• Word Spacing
h4 {
word-spacing: 10px;
}
• White Space
h5 {
white-space: nowrap;
}
By Dr. Gagandeep Kaur

TEXT SHADOW
<!DOCTYPE html>
<html>
<head>
<style>
h1 {
text-shadow: 2px 2px 10px red;
}
</style>
</head>
<body>
<h1>Text-shadow effect!</h1>
</body>
</html>
By Dr. Gagandeep Kaur

FONT
• Font-style : property has three values like normal, italic and oblique(similar to italic).
• Font-variant : property specifies whether or not a text should be displayed in a small-caps 
font.
• Font-weight : property specifies the weight of a font:
• Font-size : property sets the size of the text.
• Font-family : property should hold several font names as a "fallback" system. If the browser 
does not support the first font, it tries the next font, and so on.
By Dr. Gagandeep Kaur

FONT EXAMPLE
<!DOCTYPE html>
<html>
<head>
<style>
.serif { font-family: "Times New Roman", Times, serif; }
.normal { font-style: normal; }
.italic { font-style: italic; }
.oblique { font-style: oblique; }
.weightnormal {  font-weight: normal;}
.light {  font-weight: lighter;}
.thick {  font-weight: bold;}
.thicker {  font-weight: 900;}
.fontnormal {  font-variant: normal;}
.small {  font-variant: small-caps;}
</style>
</head>
<body style="font-size: 22px;">
<h1>CSS font-family</h1>
<p class="serif">This is a paragraph, shown in the Times New Roman font.</p>
<p class="normal">This is a paragraph in normal style.</p>
<p class="italic">This is a paragraph in italic style.</p>
<p class="oblique">This is a paragraph in oblique style.</p>
<p class=“weightnormal">This is a paragraph.</p>
<p class="light">This is a paragraph.</p>
<p class="thick">This is a paragraph.</p>
<p class="thicker">This is a paragraph.</p>
<p class=“fontnormal">My name is Hege Refsnes.</p>
<p class="small">My name is Hege Refsnes.</p>
</body>
</html>
By Dr. Gagandeep Kaur

LIST
• List-style-type : (if a list-style-image is specified, the value of this property will be displayed if the 
image for some reason cannot be displayed)
• List-style-position : (specifies whether the list-item markers should appear inside or outside the 
content flow)
• List-style-image : (specifies an image as the list item marker)
By Dr. Gagandeep Kaur

LIST-STYLE-TYPE EXAMPLE
<!DOCTYPE html>
<html>
<head>
<style>
a {list-style-type: circle; }
b {  list-style-type: square;}
c {  list-style-type: upper-roman;}
d {  list-style-type: lower-alpha;}
</style>
</head>
<body>
<p>Example of unordered lists:</p>
<ul class="a">
<li>Coffee</li>
<li>Tea</li>
</ul>
<ul class="b">
<li>Coffee</li>
<li>Tea</li>
</ul>
<p>Example of ordered lists:</p>
<ol class="c">
<li>Coffee</li>
<li>Tea</li>
</ol>
<ol class="d">
<li>Coffee</li>
<li>Tea</li>
</ol>
</body>
</html>
By Dr. Gagandeep Kaur

LIST-STYLE-POSITION EXAMPLE
<!DOCTYPE html>
<html>
<head>
<style>
a {  list-style-position: outside;}
b {  list-style-position: inside;}
</style>
</head>
<body>
<h1>The list-style-position Property</h1>
<h2>list-style-position: outside (default):</h2>
<ul class="a">
<li>Coffee - A brewed drink prepared from roasted coffee beans, which are the seeds of berries from the Coffee plant</li>
<li>Coffee - A brewed drink prepared from roasted coffee beans, which are the seeds of berries from the Coffee plant</li>
<li>Coffee - A brewed drink prepared from roasted coffee beans, which are the seeds of berries from the Coffee plant</li>
</ul>
<h2>list-style-position: inside:</h2>
<ul class="b">
<li>Coffee - A brewed drink prepared from roasted coffee beans, which are the seeds of berries from the Coffee plant</li>
<li>Coffee - A brewed drink prepared from roasted coffee beans, which are the seeds of berries from the Coffee plant</li>
<li>Coffee - A brewed drink prepared from roasted coffee beans, which are the seeds of berries from the Coffee plant</li>
</ul>
</body>
</html>
By Dr. Gagandeep Kaur

LIST-STYLE-IMAGE EXAMPLE
<!DOCTYPE html>
<html>
<head>
<style>
ul {
list-style-image: url('sqpurple.gif');
}
</style>
</head>
<body>
<h2>CSS Lists</h2>
<p>The list-style-image property specifies an image as the list item marker:</p>
<ul>
<li>Coffee</li>
<li>Tea</li>
<li>Coca Cola</li>
</ul>
</body>
</html>
By Dr. Gagandeep Kaur

TABLE
• Table border : To specify table borders in CSS, use the border property.
• Full-width Table : If you need a table that should span the entire screen (full-width), add width: 
100% to the table element.
• Collapse Table Border : border-collapse property sets whether the table borders should be 
collapsed into a single border.
• Height Property : It is defined by height property.
• Responsive Table : A responsive table will display a horizontal scroll bar if the screen is too small to 
display the full content:
By Dr. Gagandeep Kaur

TABLE EXAMPLE
<!DOCTYPE html>
<html>
<head>
<style>
table, th, td {  border: 1px solid black; }
table {
width: 100%;
border-collapse: collapse;
}
th {  height: 70px;}
</style>
</head>
<body>
<table>
<tr>
<th>Firstname</th>
<th>Lastname</th>
</tr>
<tr>
<td>Peter</td>
<td>Griffin</td>
</tr>
<tr>
<td>Lois</td>
<td>Griffin</td>
</tr>
</table>
</body>
</html> By Dr. Gagandeep Kaur

DISPLAY
Display property is the most important CSS property for controlling layout.
Block-level Elements : A block-level element always starts on a new line and takes up the full width available (stretches out to 
the left and right as far as it can).
Examples of block-level elements:
• <div>
• <h1> - <h6>
• <p>
• <form>
• <header>
• footer>
• <section>
Inline Elements : An inline element does not start on a new line and only takes up as much width as necessary.
Examples of inline elements:
<span>
<a>
<img>
By Dr. Gagandeep Kaur

DISPLAY BLOCK
<!DOCTYPE html>
<html>
<head>
<style>
a {
display: block;
}
</style>
</head>
<body>
<p>Display links as block elements:</p>
<a href="/html/default.asp" target="_blank">HTML</a>
<a href="/css/default.asp" target="_blank">CSS</a>
<a href="/js/default.asp" target="_blank">JavaScript</a>
</body>
</html>
By Dr. Gagandeep Kaur

DISPLAY NONE
<!DOCTYPE html>
<html>
<head>
<style>
.hidden {
display: none;
}
</style>
</head>
<body>
<h1>This is a visible heading</h1>
<h1 class="hidden">This is a hidden heading</h1>
<p>Notice that the h1 element with display: none; does not take up any space.</p>
</body>
</html>
By Dr. Gagandeep Kaur

VISIBILITY:HIDDEN
<!DOCTYPE html>
<html>
<head>
<style>
.hidden {
visibility: hidden;
}
</style>
</head>
<body>
<h1>This is a visible heading</h1>
<h1 class="hidden">This is a hidden heading</h1>
<p>Notice that the hidden heading still takes up space.</p>
</body>
</html>
By Dr. Gagandeep Kaur

DISPLAY INLINE
<!DOCTYPE html>
<html>
<head>
<style>
li {
display: inline;
}
</style>
</head>
<body>
<p>Display a list of links as a horizontal menu:</p>
<ul>
<li><a href="/html/default.asp" target="_blank">HTML</a></li>
<li><a href="/css/default.asp" target="_blank">CSS</a></li>
<li><a href="/js/default.asp" target="_blank">JavaScript</a></li>
</ul>
</body>
</html>
By Dr. Gagandeep Kaur

MAX-WIDTH
<!DOCTYPE html>
<html>
<head>
<style>
.ex1 {
width: 500px;
border: 3px solid #73AD21;
}
.ex2 {
max-width: 500px;
border: 3px solid #73AD21;
}
</style>
</head>
<body>
<div class="ex1">This div element has width: 500px;</div>
<br>
<div class="ex2">This div element has max-width: 500px;</div>
</body>
</html>
By Dr. Gagandeep Kaur

POSITION
Position : property specifies the type of positioning method used for an element (static, relative, fixed, absolute or 
sticky).
There are five different position values:
• Static : HTML elements are positioned static by default.
• Relative : It is positioned relative to its normal position.
• Fixed : It always stays in the same place even if the page is scrolled.
• Absolute : It is positioned relative to the nearest positioned ancestor (instead of positioned relative to the 
viewport, like fixed)
• Sticky : It is positioned based on the user's scroll position.
• Overlapping element: When elements are positioned, they can overlap other elements. Z-index property 
specifies the stack order of an element (which element should be placed in front of, or behind, the others).
By Dr. Gagandeep Kaur

STATIC EXAMPLE
<!DOCTYPE html>
<html>
<head>
<style>
div.static {
position: static;
border: 3px solid #73AD21;
}
</style>
</head>
<body>
<h2>position: static;</h2>
<p>An element with position: static; is not positioned in any special way; it is 
always positioned according to the normal flow of the page:</p>
<div class="static">
This div element has position: static;
</div>
</body>
</html>
By Dr. Gagandeep Kaur

RELATIVE EXAMPLE
<!DOCTYPE html>
<html>
<head>
<style>
div.relative {
position: relative;
left: 30px;
border: 3px solid #73AD21;
}
</style>
</head>
<body>
<h2>position: relative;</h2>
<p>An element with position: relative; is positioned relative to its normal position:</p>
<div class="relative">
This div element has position: relative;
</div>
</body>
</html>
By Dr. Gagandeep Kaur

FIXED EXAMPLE
<!DOCTYPE html>
<html>
<head>
<style>
div.fixed {
position: fixed;
bottom: 0;
right: 0;
width: 300px;
border: 3px solid #73AD21;
}
</style>
</head>
<body>
<h2>position: fixed;</h2>
<p>An element with position: fixed; is positioned relative to the viewport, which means it always stays in the same place even if 
the page is scrolled:</p>
<div class="fixed">
This div element has position: fixed;
</div>
</body>
</html> By Dr. Gagandeep Kaur

ABSOLUTE EXAMPLE
<!DOCTYPE html>
<html>
<head>
<style>
div.relative {
position: relative;
width: 400px;
height: 200px;
border: 3px solid #73AD21;
} 
div.absolute {
position: absolute;
top: 80px;
right: 0;
width: 200px;
height: 100px;
border: 3px solid #73AD21;
}
</style>
</head>
<body>
<div class="relative">This div element has position: relative;
<div class="absolute">This div element has position: absolute;</div>
</div>
</body>
</html>
By Dr. Gagandeep Kaur

OVERFLOW
Overflow property specifies whether to clip the content or to add scrollbars when the content of an 
element is too big to fit in the specified area.
Overflow property has the following values:
• Visible : Default. The overflow is not clipped. The content renders outside the element's box
• Hidden : The overflow is clipped, and the rest of the content will be invisible
• Scroll : The overflow is clipped, and a scrollbar is added to see the rest of the content
• Auto : Similar to scroll, but it adds scrollbars only when necessary
By Dr. Gagandeep Kaur

OVERFLOW VISIBLE
<!DOCTYPE html>
<html>
<head>
<style>
div {
background-color: #eee;
width: 200px;
height: 50px;
border: 1px dotted black;
overflow: visible;
}
</style>
</head>
<body>
<h2>CSS Overflow</h2>
<p>By default, the overflow is visible, meaning that it is not clipped and it renders outside the element's box:</p>
<div>You can use the overflow property when you want to have better control of the layout. The overflow property specifies what 
happens if content overflows an element's box.</div>
</body>
</html>
By Dr. Gagandeep Kaur

OVERFLOW HIDDEN
<!DOCTYPE html>
<html>
<head>
<style>
div {
background-color: #eee;
width: 200px;
height: 50px;
border: 1px dotted black;
overflow: hidden;
}
</style>
</head>
<body>
<h2>CSS Overflow</h2>
<p>With the hidden value, the overflow is clipped, and the rest of the content is hidden:</p>
<p>Try to remove the overflow property to understand how it works.</p>
<div>You can use the overflow property when you want to have better control of the layout. The overflow property specifies what 
happens if content overflows an element's box.</div>
</body>
</html>
By Dr. Gagandeep Kaur

OVERFLOW SCROLL
<!DOCTYPE html>
<html>
<head>
<style>
div {
background-color: #eee;
width: 200px;
height: 100px;
border: 1px dotted black;
overflow: scroll;
}
</style>
</head>
<body>
<h2>CSS Overflow</h2>
<p>Setting the overflow value to scroll, the overflow is clipped and a scrollbar is added to scroll inside the box. Note that this will 
add a scrollbar both horizontally and vertically (even if you do not need it):</p>
<div>You can use the overflow property when you want to have better control of the layout. The overflow property specifies what 
happens if content overflows an element's box.</div>
</body>
</html>
By Dr. Gagandeep Kaur

OVERFLOW AUTO
<!DOCTYPE html>
<html>
<head>
<style>
div {
background-color: #eee;
width: 200px;
height: 50px;
border: 1px dotted black;
overflow: auto;
}
</style>
</head>
<body>
<h2>CSS Overflow</h2>
<p>The auto value is similar to scroll, only it add scrollbars when necessary:</p>
<div>You can use the overflow property when you want to have better control of the layout. The overflow property specifies what 
happens if content overflows an element's box.</div>
</body>
</html>
By Dr. Gagandeep Kaur

OVERFLOW-X & OVERFLOW-Y
<!DOCTYPE html>
<html>
<head>
<style>
div {
background-color: #eee;
width: 200px;
height: 50px;
border: 1px dotted black;
overflow-x: hidden;
overflow-y: scroll;
}
</style>
</head>
<body>
<h2>CSS Overflow</h2>
<p>You can also change the overflow of content horizontally or vertically.</p>
<p>overflow-x specifies what to do with the left/right edges of the content.<br>
overflow-y specifies what to do with the top/bottom edges of the content.</p>
<div>You can use the overflow property when you want to have better control of the layout. The overflow property specifies what 
happens if content overflows an element's box.</div>
</body>
</html>
By Dr. Gagandeep Kaur

FLOAT
Float property is used for positioning and formatting content e.g. let an image float left to the text in a 
container.
Float property can have one of the following values:
• left - The element floats to the left of its container
• right - The element floats to the right of its container
• none - The element does not float (will be displayed just where it occurs in the text). This is default
• inherit - The element inherits the float value of its parent
By Dr. Gagandeep Kaur

FLOAT RIGHT
<!DOCTYPE html>
<html>
<head>
<style>
img {
float: right;
}
</style>
</head>
<body>
<p><img src="https://computingconf.com/images/iacc-2020-logo.png" alt="" style="width:170px;height:170px;">
Lorem ipsum dolor sit amet, consectetur adipiscing elit. Phasellus imperdiet, nulla et dictum interdum, nisi lorem egestas odio, 
vitae scelerisque enim ligula venenatis dolor. Maecenas nisl est, ultrices nec congue eget, auctor vitae massa. Fusce luctus
vestibulum augue ut aliquet. Mauris ante ligula, facilisis sed ornare eu, lobortis in odio. Praesent convallis urna a lacus interdum ut
hendrerit risus congue. Nunc sagittis dictum nisi, sed ullamcorper ipsum dignissim ac. </p>
</body>
</html>
By Dr. Gagandeep Kaur

FLOAT LEFT
<!DOCTYPE html>
<html>
<head>
<style>
img {
float: left;
}
</style>
</head>
<body>
<p><img src="https://computingconf.com/images/iacc-2020-logo.png" alt="" style="width:170px;height:170px;">
Lorem ipsum dolor sit amet, consectetur adipiscing elit. Phasellus imperdiet, nulla et dictum interdum, nisi lorem egestas odio, 
vitae scelerisque enim ligula venenatis dolor. Maecenas nisl est, ultrices nec congue eget, auctor vitae massa. Fusce luctus
vestibulum augue ut aliquet. Mauris ante ligula, facilisis sed ornare eu, lobortis in odio. Praesent convallis urna a lacus interdum ut
hendrerit risus congue. Nunc sagittis dictum nisi, sed ullamcorper ipsum dignissim ac. </p>
</body>
</html>
By Dr. Gagandeep Kaur

FLOAT NONE
<!DOCTYPE html>
<html>
<head>
<style>
img {
float: none;
}
</style>
</head>
<body>
<p>In this example, the image will be displayed just where it occurs in the text (float: none;).</p>
<p><img src="https://computingconf.com/images/iacc-2020-logo.png" alt="" style="width:170px;height:170px;">
Lorem ipsum dolor sit amet, consectetur adipiscing elit. Phasellus imperdiet, nulla et dictum interdum, nisi lorem egestas odio, 
vitae scelerisque enim ligula venenatis dolor. Maecenas nisl est, ultrices nec congue eget, auctor vitae massa. Fusce luctus
vestibulum augue ut aliquet. Mauris ante ligula, facilisis sed ornare eu, lobortis in odio. Praesent convallis urna a lacus interdum ut
hendrerit risus congue. Nunc sagittis dictum nisi, sed ullamcorper ipsum dignissim ac. </p>
</body>
</html>
By Dr. Gagandeep Kaur
