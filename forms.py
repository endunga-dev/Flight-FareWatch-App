from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, DateField
from wtforms.validators import DataRequired, Optional, ValidationError

# Flight search form
class FlightSearchForm(FlaskForm):
    origin = StringField(
        label="FROM (ORIGIN):",
        validators=[DataRequired()],
        render_kw={
            "placeholder": 'City or IATA (e.g. ATL)',
        }
    )
    destination = StringField(
        label="TO (DESTINATION):",
        validators=[DataRequired()],
        render_kw={
            "placeholder": 'City or IATA (e.g. LHR)',
        }
    )
    depart_date = DateField(
        label="DEPARTURE DATE:", validators=[DataRequired()], format="%Y-%m-%d"
    )
    return_date = DateField(
        label="RETURN (OPTIONAL):", validators=[Optional()], format="%Y-%m-%d"
    )
    submit = SubmitField("Go!")

    def validate_return_date(self, field):
        if field.data and self.depart_date.data and field.data < self.depart_date.data:
            raise ValidationError("Return date cannot be before departure date.")