-- Replace recursive membership policies with a narrowly scoped SECURITY DEFINER helper.
-- The function owner must be a trusted migration/DB owner, not an application login role.
CREATE SCHEMA IF NOT EXISTS private;
REVOKE ALL ON SCHEMA private FROM PUBLIC;
GRANT USAGE ON SCHEMA private TO authenticated;

CREATE OR REPLACE FUNCTION private.is_organization_member(
    requested_organization_id uuid,
    requested_user_id uuid DEFAULT auth.uid()
)
RETURNS boolean
LANGUAGE sql
STABLE
SECURITY DEFINER
SET search_path = ''
AS $$
    SELECT EXISTS (
        SELECT 1
        FROM public.organization_members AS om
        WHERE om.organization_id = requested_organization_id
          AND om.user_id = requested_user_id
    );
$$;

REVOKE ALL ON FUNCTION private.is_organization_member(uuid, uuid) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION private.is_organization_member(uuid, uuid) TO authenticated;

DROP POLICY IF EXISTS "Users can view organizations they are members of" ON public.organizations;
CREATE POLICY "Members can view their organizations"
    ON public.organizations
    FOR SELECT
    TO authenticated
    USING (private.is_organization_member(id, auth.uid()));

DROP POLICY IF EXISTS "Users can view sibling members" ON public.organization_members;
CREATE POLICY "Members can view organization members"
    ON public.organization_members
    FOR SELECT
    TO authenticated
    USING (
        user_id = auth.uid()
        OR private.is_organization_member(organization_id, auth.uid())
    );

-- Membership writes are intentionally denied to ordinary authenticated users.
-- Add narrowly scoped owner/admin policies only alongside an audited invitation flow.

DROP POLICY IF EXISTS "Multitenant Data Isolation Policy" ON public.tenant_data;
CREATE POLICY "Members can access tenant data"
    ON public.tenant_data
    FOR ALL
    TO authenticated
    USING (private.is_organization_member(organization_id, auth.uid()))
    WITH CHECK (private.is_organization_member(organization_id, auth.uid()));
