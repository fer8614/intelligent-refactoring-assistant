def calculate_total(items):
    total = 0
    for item in items:
        if item.price > 0:
            if item.discount > 0:
                total += item.price - (item.price * item.discount / 100)
            else:
                total += item.price
    return total

def process_data(data):
    result = []
    for i in range(len(data)):
        if data[i] is not None:
            if data[i] > 0:
                result.append(data[i] * 2)
            else:
                result.append(0)
        else:
            result.append(None)
    return result

class UserManager:
    def __init__(self):
        self.users = []
    
    def add_user(self, name, email, age):
        user = {
            'name': name,
            'email': email,
            'age': age
        }
        self.users.append(user)
    
    def get_user_by_email(self, email):
        for user in self.users:
            if user['email'] == email:
                return user
        return None
    
    def get_adult_users(self):
        adults = []
        for user in self.users:
            if user['age'] >= 18:
                adults.append(user)
        return adults
