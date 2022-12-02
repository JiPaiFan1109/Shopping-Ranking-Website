#***<center>COMP3019J</center>***

___
**<center>Member:</center>**
<center>20205776 Li Luyi <br>
20205728 Li Biyao</center>

___
##Description:
**Product Ranking Website:** <br>
*Basic requirements*:

Registered merchants can upload a series of products and product information,
including description, picture and price.

Registered users should be able to browse the product and leave positive/negative comments, including giving stars and comments.

##Functions:

All the functions have been achieved in this project will be demonstrated  in detail as followed. 

#### Login & Register:
1. The users can log in and register.
2. The roles of users are divided into `Merchant` and `Customer`.
3. `Merchant` account and `Customer` account can be logged in simultaneously without conflict.

#### Visitor Browsing:
1. Visitors who are not logged in have access to multiple pages.
2. The content displayed on the visitor-accessible page is partially different from the content displayed on the page after user login.
3. Visitors cannot access the upload product page.
4. When visitors access a page displaying a single product, only existing comments are displayed, but they do not have permission to comment on the product.

#### Upload Product:
1. Only merchants have permission to upload products.
2. Merchants need to upload product name, product picture, product price and product description when uploading products.

#### Product Exhibition:
1. You can jump to a single product display page through the scrolling display of the homepage and the all products overview page.
2. The product display page shows all information and reviews of the current product.
3. This page implements the comment function for `customers` only.

#### Comment:
1. Individual product display pages will show all reviews for the current product.
2. Everyone has permission to see reviews, but only `customers` can comment on current products.

#### All Products Overview:
1. Everyone has access to the page where the all products overview is displayed.
2. From this page you can jump to the display page of the individual products selected by clicking on them.
3. This page displays all the `merchants` who have uploaded the products, so users can click the merchant to the single merchant page which display all the products the chosen merchant have uploaded. 

#### Light/Dark mode:
1. Switch mode for all customer version pages via ajax.
2. Click the `moon` and `sun` icons in the navigation bar to switch the light/dark mode.
3. Clicking on the `moon` icon will change all the pages of the customer version to "dark" mode.
4. Clicking on the `sun` icon will change all the pages of the customer version to "light" mode.

#### Remove All Records in the Database:


< GitLab Link >
[ TEAM_11 ]*<u><https://csgitlab.ucd.ie/Quasimodo/3019jproject><u/>*
