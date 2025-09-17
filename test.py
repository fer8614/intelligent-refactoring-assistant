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