BEGIN TRANSACTION;
CREATE TABLE "blog_posts" (
	"id"	INTEGER NOT NULL,
	"title"	VARCHAR(250) NOT NULL,
	"date"	VARCHAR(250) NOT NULL,
	"body"	TEXT NOT NULL,
	"author"	VARCHAR(250) NOT NULL,
	"img_url"	VARCHAR(250) NOT NULL,
	"subtitle"	VARCHAR(250) NOT NULL,
	UNIQUE("title"),
	PRIMARY KEY("id")
);
INSERT INTO "blog_posts" VALUES(2,'Lego is fun','July 19, 2023','<p><strong>Lego</strong> (<a href="https://en.wikipedia.org/wiki/Help:IPA/English">/ˈlɛɡoʊ/</a> <a href="https://en.wikipedia.org/wiki/Help:Pronunciation_respelling_key"><em>LEG-oh</em></a>, <small>Danish:&nbsp;</small><a href="https://en.wikipedia.org/wiki/Help:IPA/Danish">[ˈle̝ːko]</a>;<a href="https://en.wikipedia.org/wiki/Lego#cite_note-1">[1]</a> stylized as <strong>LEGO</strong>) is a line of plastic <a href="https://en.wikipedia.org/wiki/Construction_toy">construction toys</a> that are manufactured by <a href="https://en.wikipedia.org/wiki/The_Lego_Group">the Lego Group</a>, a privately held company based in <a href="https://en.wikipedia.org/wiki/Billund,_Denmark">Billund</a>, <a href="https://en.wikipedia.org/wiki/Denmark">Denmark</a>. Lego consists of variously colored <a href="https://en.wikipedia.org/wiki/Interchangeable_parts">interlocking</a> plastic bricks made of <a href="https://en.wikipedia.org/wiki/Acrylonitrile_butadiene_styrene">acrylonitrile butadiene styrene</a> that accompany an array of <a href="https://en.wikipedia.org/wiki/Gear">gears</a>, figurines called <a href="https://en.wikipedia.org/wiki/Lego_minifigure">minifigures</a>, and various other parts. Lego pieces can be assembled and connected in many ways to construct objects, including vehicles, buildings, and working robots. Anything constructed can be taken apart again, and the pieces reused to make new things.</p>

<p>The Lego Group began manufacturing the interlocking toy bricks in 1949. <a href="https://en.wikipedia.org/wiki/List_of_Lego_films_and_TV_series">Films</a>, <a href="https://en.wikipedia.org/wiki/List_of_Lego_video_games">games</a> competitions, and eight <a href="https://en.wikipedia.org/wiki/Legoland">Legoland</a> <a href="https://en.wikipedia.org/wiki/Amusement_park">amusement parks</a> have been developed under the brand. As of July&nbsp;2015, 600&nbsp;billion Lego parts had been produced.</p>
','Arav Pant','https://upload.wikimedia.org/wikipedia/commons/thumb/3/32/Lego_Color_Bricks.jpg/2560px-Lego_Color_Bricks.jpg','Build yourself');
INSERT INTO "blog_posts" VALUES(3,'Python Trivia','July 20, 2023','<p><strong>Monty Python</strong> (also collectively known as <strong>the Pythons</strong>) were a British <a href="https://en.wikipedia.org/wiki/Comedy_troupe">comedy troupe</a> formed in 1969 consisting of <a href="https://en.wikipedia.org/wiki/Graham_Chapman">Graham Chapman</a>, <a href="https://en.wikipedia.org/wiki/John_Cleese">John Cleese</a>, <a href="https://en.wikipedia.org/wiki/Terry_Gilliam">Terry Gilliam</a>, <a href="https://en.wikipedia.org/wiki/Eric_Idle">Eric Idle</a>, <a href="https://en.wikipedia.org/wiki/Terry_Jones">Terry Jones</a>, and <a href="https://en.wikipedia.org/wiki/Michael_Palin">Michael Palin</a>. The group came to prominence for the <a href="https://en.wikipedia.org/wiki/Sketch_comedy">sketch comedy</a> series <em><a href="https://en.wikipedia.org/wiki/Monty_Python%27s_Flying_Circus">Monty Python&#39;s Flying Circus</a></em> (1969&ndash;1974). Their work then developed into a larger collection that included live shows, films, albums, books, and musicals; their influence on comedy has been compared to <a href="https://en.wikipedia.org/wiki/The_Beatles">the Beatles</a>&#39; influence on music. Their sketch show has been called &quot;an important moment in the evolution of television comedy&quot;</p>
','Jack Bauer','https://upload.wikimedia.org/wikipedia/commons/4/47/Monty_Python_Live_02-07-14_12_46_43_%2814415411808%29.jpg','Where did the name come from?');
CREATE TABLE comments(post INTEGER NOT NULL PRIMARY KEY, user NOT NULL, comment NOT NULL);
INSERT INTO "comments" VALUES(2,'Arnav Somani','I love lego and your post too!');
COMMIT;
