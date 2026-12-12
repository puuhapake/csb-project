Install Django if it is not already installed: `pip install django` It is recommended to set up a [virtual environment](https://docs.python.org/3/library/venv.html) first.

Run the following commands in a terminal:
```bash
$ cd csbsite
$ rm db.sqlite3
$ python manage.py migrate
$ python manage.py shell
>>> import seed
>>> quit()
$ cd ..
$ python csbsite/manage.py runserver
```

In a browser, navigate to `localhost:8000/forum`. Two accounts will have been created:
```
bob:squarepants
alice:redqueen
```

To test CSRF, run `$ python csrf-demo/manage.py runserver localhost:8001`.
Keep the main site running and ensure you are logged in as bob.
CSRF targets post id 1, so if you deleted bob's first post, re-run the setup steps first.
