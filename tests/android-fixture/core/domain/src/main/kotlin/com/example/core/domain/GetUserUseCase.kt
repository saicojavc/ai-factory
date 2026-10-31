package com.example.core.domain

interface GetUserUseCase {
    suspend operator fun invoke(id: String): User
}

data class User(val id: String, val name: String)
