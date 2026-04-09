from flask import Flask, render_template, request
import boto3
from decimal import Decimal

app = Flask(__name__)

# DynamoDB connection
dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
table = dynamodb.Table('expenses')

# SNS connection
sns = boto3.client('sns', region_name='us-east-1')

SNS_TOPIC_ARN = "arn:aws:sns:ap-southeast-2:495680546572:BudgetAlerts"

BUDGET_LIMIT = 1000

@app.route('/')
def index():
    response = table.scan()
    expenses = response['Items']

    total = sum(float(item['amount']) for item in expenses)

    return render_template('index.html', expenses=expenses, total=total, budget=BUDGET_LIMIT)

@app.route('/add', methods=['POST'])
def add_expense():
    name = request.form['name']
    amount = Decimal(request.form['amount'])

    table.put_item(
        Item={
            'name': name,
            'amount': amount
        }
    )

    # Check budget
    response = table.scan()
    expenses = response['Items']
    total = sum(float(item['amount']) for item in expenses)

    if total > BUDGET_LIMIT:
        sns.publish(
            TopicArn=SNS_TOPIC_ARN,
            Message=f"⚠ Budget exceeded! Total spending: {total}",
            Subject="Budget Alert"
        )

    return index()

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000)
