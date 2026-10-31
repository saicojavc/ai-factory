package com.example.core.network

import retrofit2.http.GET
import retrofit2.http.Path

interface ApiService {
    @GET("users/{id}")
    suspend fun user(@Path("id") id: String): UserDto
}

data class UserDto(val id: String, val name: String)
