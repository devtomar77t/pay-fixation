Run it on your PC

You need Python 3.10 or later (on Windows, tick "Add Python to PATH" when installing). Unzip payfix.zip, open a terminal inside the payfix folder, and run:

bash
python -m venv venv
venv\Scripts\activate          # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed           # loads the pay tables
python manage.py createsuperuser
python manage.py runserver

Open http://127.0.0.1:8000 and log in with the user you created. Next time, you only need the activate and runserver lines.

How to use it
Under Employees, add a person.
Add events in order (1, 2, 3…). The first must be Initial / manual pay, with its date and pay.
For each event, choose the level and rule. Dates fill in automatically for increments and revisions; enter them for ACP and promotion.
Save, then click Show pay in the employee list.

To change numbers, use Commissions (factor, increment %) and Levels (table stages). For the 8th CPC, add a commission with the "Pay matrix" method, then add its levels.

Check before relying on it
Not every rule is tested. The 66 rows don't cover SG/SSG, 5th CPC revision, same-scale promotion, promotion after ACP or lowest pay. Verify these against known cases.
5th CPC "22B two increments" gives only one increment, because your Excel formula does that. Please confirm with the government order.
Column BK's wrong-row problem isn't copied; the app uses the current row's rule.
Left out: printing and the Software pay sheet. For a withheld increment, use No increment.

Run python manage.py test pay after changing any rule in the code. The test uses the original table values, so your edits in the app don't affect it. This setup is for your own PC only; it needs security changes before being hosted for others.
