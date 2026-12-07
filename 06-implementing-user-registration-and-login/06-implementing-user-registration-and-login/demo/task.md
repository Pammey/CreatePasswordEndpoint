### Build a Password Change Endpoint

**Difficulty:** Intermediate  
**Estimated duration:** 10–15 minutes

Create a `PUT /users/{user_id}/password` endpoint.

**Requirements:**

1. Accept the user's current password and a new password.
2. Find the user using their ID.
3. Verify that the current password is correct.
4. Hash the new password using `bcrypt`.
5. Update the user's `password_hash` in MySQL.
6. Return a success message.

**Expected outcome:** Students should understand how password verification and hashing work together when updating user credentials.

**Note:** This is a simplified classroom exercise. In a real application, the user's identity must be authenticated rather than trusting an arbitrary user ID.