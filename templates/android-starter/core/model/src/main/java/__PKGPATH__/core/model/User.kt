package __PKG__.core.model

/** Modelo de dominio: lo que cruza capas. Ni DTO de red ni entidad de Room. */
data class User(
    val id: String,
    val name: String,
    val email: String,
)
