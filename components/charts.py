import plotly.express as px


def bar_chart(df, x, y, title, color=None):
    return px.bar(df, x=x, y=y, color=color, title=title)


def line_chart(df, x, y, title, color=None):
    return px.line(df, x=x, y=y, color=color, title=title)


def pie_chart(df, names, values, title):
    return px.pie(df, names=names, values=values, title=title)