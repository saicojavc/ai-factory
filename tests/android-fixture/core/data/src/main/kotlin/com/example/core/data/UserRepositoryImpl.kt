package com.example.core.data

import com.example.core.domain.GetUserUseCase
import com.example.core.domain.User
import com.example.core.network.ApiService

class UserRepositoryImpl(private val api: ApiService) : GetUserUseCase {
    override suspend fun invoke(id: String): User = api.user(id).toDomain()
}
