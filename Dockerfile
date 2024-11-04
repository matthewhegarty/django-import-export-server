FROM python:3.12.7
ARG build_env=dev

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

RUN mkdir -p /home/app
RUN groupadd app && useradd --shell /bin/bash -g app app

ENV HOME=/home/app
ENV APP_HOME=/home/app/server
RUN mkdir $APP_HOME
WORKDIR $APP_HOME

RUN apt-get -q update && apt-get -qy install netcat-traditional make

# copy requirements only so that we can build dependencies
COPY ./requirements  $APP_HOME/requirements/

ENV VIRTUAL_ENV=/opt/venv
RUN python3 -m venv $VIRTUAL_ENV
ENV PATH="$VIRTUAL_ENV/bin:$PATH"

RUN pip install --upgrade pip
RUN pip install -r requirements/${build_env}.txt

COPY ./docker/wait-for /usr/local/bin/
COPY ./docker/entrypoint.sh $APP_HOME/

COPY server/core $APP_HOME/server/core/
COPY config $APP_HOME/config/

COPY playervis/staticfiles $APP_HOME/staticfiles/
COPY playervis/templates $APP_HOME/templates/
COPY playervis/users $APP_HOME/users/
COPY playervis/importapi $APP_HOME/importapi/
COPY manage.py $APP_HOME/

RUN chown -R app:app $HOME
USER app

EXPOSE 8000
ENTRYPOINT ["/home/app/server/entrypoint.sh"]
