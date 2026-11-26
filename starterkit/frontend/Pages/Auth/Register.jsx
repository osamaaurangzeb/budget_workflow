import React from "react"
import { Head, useForm } from "@inertiajs/react"
import { Button } from "@/Components/ui/button"
import { Input } from "@/Components/ui/input"
import { AuthLayout } from "@/Layouts/AuthLayout"
import { useRoute } from "@/composables/useRoute"

export default function Register({ form: initialForm, errors = {} }) {
  const route = useRoute()
  const form = useForm(initialForm)
  const submit = (e) => { e.preventDefault(); form.post(route("client_register")) }
  const fieldError = (name) => (errors[name] || form.errors[name]) && <p className="text-sm text-destructive">{(errors[name] || [form.errors[name]]).flat().filter(Boolean).join(" ")}</p>
  return <form onSubmit={submit} className="mx-auto flex max-w-md flex-col gap-4">
    <Head title="Create client account"/>
    <h1 className="text-2xl font-semibold">Create a Client account</h1>
    {errors.non_field_errors?.map((e,i)=><p key={i} className="text-sm text-destructive">{e}</p>)}
    {[["username","Username"],["email","Email"],["first_name","First name"],["last_name","Last name"],["password","Password"],["confirm_password","Confirm password"]].map(([name,label])=><label key={name} className="grid gap-2 text-sm">{label}<Input type={name.includes("password")?"password":name==="email"?"email":"text"} autoComplete={name.includes("password")?"new-password":name==="email"?"email":undefined} value={form.data[name]??""} onChange={e=>form.setData(name,e.target.value)} />{fieldError(name)}</label>)}
    <Button disabled={form.processing}>Create account</Button>
    <p className="text-sm text-muted-foreground">Client accounts only. Manager accounts are provisioned by administrators.</p>
  </form>
}
Register.layout = page => <AuthLayout>{page}</AuthLayout>
